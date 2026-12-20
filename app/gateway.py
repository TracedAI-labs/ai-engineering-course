"""A tiny AI gateway: per-thread token budget, model fallback, one log line per call.

This is a short teaching stand-in for a real AI gateway. It keeps its totals in memory,
in one process; a real gateway is a shared service with persistent accounting.
"""
import logging
import os
import time
from collections import defaultdict

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage
from opentelemetry.trace import StatusCode

from app.settings import MAX_TOKENS
from app.tracing import tracer

log = logging.getLogger("gateway")


def chat_model(model_id: str) -> ChatAnthropic:
    # max_retries=0: a failing model fails fast, so the gateway can fall back at once.
    return ChatAnthropic(model=model_id, api_key=os.environ["LAB_ANTHROPIC_API_KEY"],
                         max_tokens=MAX_TOKENS, max_retries=0, thinking={"type": "disabled"})


class Gateway:
    def __init__(self, models: list[str], budget: int, make_model=chat_model):
        self.models, self.budget, self.make_model = models, budget, make_model
        self.used = defaultdict(int)  # thread_id -> input + output tokens so far

    def invoke(self, messages, thread_id: str, tools=None) -> AIMessage:
        if self.used[thread_id] >= self.budget:  # refuse before spending anything
            log.warning("thread=%s refused: %d of %d tokens used", thread_id, self.used[thread_id], self.budget)
            return AIMessage(f"Refused: thread {thread_id} has used its budget of {self.budget} tokens.")
        for model_id in self.models:
            llm = self.make_model(model_id)
            start = time.perf_counter()
            # One span per attempt, so a fallback shows as a failed span beside a good one.
            with tracer.start_as_current_span(f"chat {model_id}", attributes={
                    "gen_ai.operation.name": "chat", "gen_ai.request.model": model_id}) as span:
                try:
                    reply = (llm.bind_tools(tools) if tools else llm).invoke(messages)
                except Exception as exc:  # any failure: try the next model
                    span.set_attribute("error.type", type(exc).__name__)  # the type only, no text
                    span.set_status(StatusCode.ERROR)
                    log.warning("model=%s failed (%s), falling back", model_id, type(exc).__name__)
                    continue
                usage = reply.usage_metadata or {}
                tokens_in, tokens_out = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
                span.set_attribute("gen_ai.usage.input_tokens", tokens_in)
                span.set_attribute("gen_ai.usage.output_tokens", tokens_out)
                self.used[thread_id] += tokens_in + tokens_out
                log.info("model=%s thread=%s input_tokens=%d output_tokens=%d latency_ms=%d", model_id,
                         thread_id, tokens_in, tokens_out, (time.perf_counter() - start) * 1000)
                return reply
        raise RuntimeError(f"All models failed: {', '.join(self.models)}")
