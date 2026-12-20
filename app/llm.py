"""LLM client configuration."""
import os

from langchain_anthropic import ChatAnthropic

from app.settings import MAX_TOKENS, MODEL_ID


def get_model() -> ChatAnthropic:
    return ChatAnthropic(
        model=MODEL_ID,
        api_key=os.environ["LAB_ANTHROPIC_API_KEY"],
        max_tokens=MAX_TOKENS,
        thinking={"type": "disabled"},
    )
