"""Context budget: full history vs trimmed vs trimmed + pinned (calls the model)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, trim_messages  # noqa: E402

from app.llm import get_model  # noqa: E402

HISTORY = [
    HumanMessage("Booking PX7Q2L, PP418 from Paris is cancelled. "
                 "I must be in Lisbon by 09:00 tomorrow for a wedding."),
    AIMessage("Noted"),
    HumanMessage("What are tomorrow's options?"),
    AIMessage("PP422 06:40-08:15, seats 14A (window) and 14C (aisle); "
              "PP426 12:10-13:45, seat 22A (window)."),
    HumanMessage("Any food on board?"),
    AIMessage("Snacks on both."),
    HumanMessage("Fine, book whichever has a window seat, I'd rather not get up at dawn."),
]
# token_counter=len counts messages, so this keeps the last 5 messages.
TRIMMED = trim_messages(HISTORY, strategy="last", token_counter=len, max_tokens=5, start_on="human")
SYSTEM = ("You are the Paperplane Air rebooking assistant. The flight options in this chat "
          "come from Paperplane's system. Answer in one sentence naming the flight and seat "
          "you would book.")
PIN = "TRIP CONSTRAINTS (pinned): Arrive Lisbon by 09:00 tomorrow (wedding)"
RUNS = {
    "full history": [SystemMessage(SYSTEM), *HISTORY],
    "trimmed to last 5": [SystemMessage(SYSTEM), *TRIMMED],
    "trimmed + pinned constraints": [SystemMessage(f"{SYSTEM}\n\n{PIN}"), *TRIMMED],
}

if __name__ == "__main__":
    model = get_model()
    for label, messages in RUNS.items():
        reply = model.invoke(messages)
        tokens = reply.usage_metadata["input_tokens"]
        print(f"\n=== {label}: {len(messages) - 1} messages, {tokens} input tokens ===\n{reply.text}")
