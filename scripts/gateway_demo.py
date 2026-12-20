"""Gateway demo: fallback from a bad model id, then a budget refusal (calls the model)."""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.gateway import Gateway  # noqa: E402

THREAD = "pax-PPX7Q2"
BUDGET = 100  # tokens: enough for one short exchange, used up by the second
MESSAGES = [
    "My flight PP214 from Lisbon to Amsterdam on 21 December was cancelled and I have an "
    "onward connection to Nairobi. Answer with the single word OK.",
    "My booking code is PPX7Q2 and I would like to stay in the same cabin, Economy, on "
    "whichever flight you move me to. Answer with the single word OK.",
    "Please tell me which flights are still available today. Answer with the single word OK.",
]

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(name)s | %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    gateway = Gateway(["claude-not-a-real-model", "claude-haiku-5-5"], budget=BUDGET)
    for number, text in enumerate(MESSAGES, start=1):
        reply = gateway.invoke([("user", text)], THREAD)
        print(f"{number}) PASSENGER -> {text}\n   REPLY -> {reply.text}")
        print(f"   thread total: {gateway.used[THREAD]} of {BUDGET} tokens\n")
