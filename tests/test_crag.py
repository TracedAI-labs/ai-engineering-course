"""Tests for the self-correcting RAG graph with fake models; no network."""
from langchain_core.messages import AIMessage

from app.crag import HANDOFF, Answer, Grade, build_graph

QUESTION = "My flight was cancelled, can I switch to another day on my flexible ticket?"


class FakeModel:
    """Grades with the given verdicts in order; rewrites and answers with fixed text."""

    def __init__(self, verdicts, schema=None):
        self.verdicts, self.schema = verdicts, schema

    def with_structured_output(self, schema):
        return FakeModel(self.verdicts, schema)  # shares the verdict list

    def invoke(self, prompt):
        if self.schema is Grade:
            return Grade(relevant=self.verdicts.pop(0))
        if self.schema is Answer:
            return Answer(answer="You may rebook without charge.", cited=["FR-7#2"])
        return AIMessage("FLX2 cancellation rebook without charge")


def run(verdicts):
    """Return the nodes that ran, in order, and the final state."""
    nodes, state = [], {}
    for part in build_graph(FakeModel(verdicts)).stream({"question": QUESTION}, stream_mode="updates"):
        for node, update in part.items():
            nodes.append(node)
            state.update(update)
    return nodes, state


def test_no_then_yes_rewrites_once_and_answers():
    nodes, state = run(["no", "yes"])
    assert nodes == ["retrieve", "grade", "rewrite", "retrieve", "grade", "answer_question"]
    assert state["attempts"] == 2
    assert state["query"] == "FLX2 cancellation rebook without charge"
    assert state["answer"] == "You may rebook without charge." and state["cited"] == ["FR-7#2"]


def test_always_no_ends_in_fallback():
    nodes, state = run(["no", "no"])
    assert nodes[-1] == "fallback" and "answer_question" not in nodes
    assert state["attempts"] == 2
    assert state["answer"] == HANDOFF and state["cited"] == []
