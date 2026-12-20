"""Tests for the gateway with fake models; no network."""
from langchain_core.messages import AIMessage

from app import agent
from app.gateway import Gateway

CALLS = []


class FakeModel:
    def __init__(self, model_id):
        self.model_id = model_id

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        CALLS.append(self.model_id)
        if self.model_id == "broken":
            raise ConnectionError("model is down")
        usage = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}
        return AIMessage(f"hello from {self.model_id}", usage_metadata=usage)


def test_falls_back_to_next_model():
    CALLS.clear()
    reply = Gateway(["broken", "good"], budget=100, make_model=FakeModel).invoke(["hi"], "t1")
    assert reply.content == "hello from good"
    assert CALLS == ["broken", "good"]


def test_refuses_once_thread_budget_is_reached():
    CALLS.clear()
    gateway = Gateway(["good"], budget=30, make_model=FakeModel)
    replies = [gateway.invoke(["hi"], "t1").content for _ in range(3)]  # 15 tokens per call
    assert replies[:2] == ["hello from good"] * 2 and replies[2].startswith("Refused")
    assert len(CALLS) == 2  # the third call never reached a model
    assert gateway.invoke(["hi"], "another-thread").content == "hello from good"


def test_agent_model_node_goes_through_gateway(monkeypatch):
    fake = Gateway(["good"], budget=100, make_model=FakeModel)
    monkeypatch.setattr(agent, "gateway", fake)
    config = {"configurable": {"thread_id": "pax-1"}}
    result = agent.graph.invoke({"messages": [("user", "hi")], "turns": 0}, config)
    assert result["messages"][-1].content == "hello from good"
    assert fake.used == {"pax-1": 15}
