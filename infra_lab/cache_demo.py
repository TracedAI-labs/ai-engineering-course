"""Lesson 26: measure prompt caching on two real calls that share a system prompt."""
import os
import time
from datetime import datetime
from pathlib import Path

import anthropic

MODEL = "claude-haiku-5-5"
# Haiku 5.5 example prices in USD per million tokens, checked 2026-12-19.
PRICES = {"input_tokens": 0.10, "cache_creation_input_tokens": 0.125,
          "cache_read_input_tokens": 0.01, "output_tokens": 0.50}
POLICIES = sorted(Path(__file__).parent.parent.glob("data/policies/*.md"))
MESSAGES = [
    "My flight to Denver was cancelled. Can I get a refund on a saver fare?",
    "My Denver flight got cancelled and I have a checked bag. What happens to it?",
]


def system_blocks():
    """One text block holding only the policies, so it is byte-identical on every call."""
    text = "\n\n".join(p.read_text() for p in POLICIES)
    return [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]


client = anthropic.Anthropic(api_key=os.environ["LAB_ANTHROPIC_API_KEY"])
for number, message in enumerate(MESSAGES, start=1):
    if number > 1:
        time.sleep(3)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # after the cache breakpoint
    response = client.messages.create(
        model=MODEL,
        max_tokens=150,
        system=system_blocks(),
        messages=[{"role": "user", "content": f"Current time: {now}\n\n{message}"}],
    )
    print(f"call {number}:")
    cost = 0.0
    for field, price in PRICES.items():
        tokens = getattr(response.usage, field) or 0
        cost += tokens * price / 1e6
        print(f"  {field:<28} {tokens:>6}")
    print(f"  cost                         ${cost:.6f}")
