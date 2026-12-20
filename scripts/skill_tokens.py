"""Compare the token cost of a full skill vs. its index line, then run the agent (calls the model)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import HumanMessage, SystemMessage  # noqa: E402

from app.agent import SYSTEM_PROMPT, graph  # noqa: E402
from app.llm import get_model  # noqa: E402
from app.skills import SKILLS_DIR, skill_index  # noqa: E402

SHORT = "Hi, my flight was cancelled."
REQUEST = (
    "PP214 to Amsterdam was cancelled, booking PPX7Q2. "
    "I connect to PP518 for Nairobi. Please rebook me."
)


def input_tokens(skills_text: str) -> int:
    messages = [SystemMessage(f"{SYSTEM_PROMPT}\n\n{skills_text}"), HumanMessage(SHORT)]
    return get_model().invoke(messages).usage_metadata["input_tokens"]


if __name__ == "__main__":
    full = (SKILLS_DIR / "rebook-cancelled-flight" / "SKILL.md").read_text(encoding="utf-8")
    print(f"input_tokens, full SKILL.md in prompt: {input_tokens(full)}")
    print(f"input_tokens, index only:              {input_tokens(skill_index())}")

    result = graph.invoke({"messages": [("user", REQUEST)], "turns": 0})
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []):
            print(f"TOOL CALL -> {call['name']}({call['args']})")
    print(f"AGENT -> {result['messages'][-1].text}")
