"""Compare per-turn API cost against renting a GPU by the hour."""

# example list prices, checked 2026-12-19, see research.md
PRICES = {
    "models": {  # USD per million tokens; cache_read is a multiplier on the input price
        "Sonnet 5.5": {"input": 2.00, "output": 10.00, "cache_read": 0.05},
        "Haiku 5.5": {"input": 0.10, "output": 0.50, "cache_read": 0.1},
    },
    "gpu_hourly": {  # USD per hour, H100 SXM rental
        "Lambda": 4.89,
        "RunPod": 4.39,
    },
}
PREFIX_TOKENS = 20_000
OUTPUT_TOKENS = 150
BATCH_DISCOUNT = 0.5


def turn_cost(model, cached=False, prefix_tokens=PREFIX_TOKENS, output_tokens=OUTPUT_TOKENS):
    """USD for one turn. cached=True means the whole prefix is read from a warm cache."""
    price = PRICES["models"][model]
    input_price = price["input"] * (price["cache_read"] if cached else 1)
    return (prefix_tokens * input_price + output_tokens * price["output"]) / 1e6


def breakeven_turns_per_day(gpu_hourly, cost_per_turn):
    """Turns per day at which API spend equals renting the GPU around the clock."""
    return gpu_hourly * 24 / cost_per_turn


def batch_cost(model, turns, discount=BATCH_DISCOUNT):
    """USD for `turns` uncached turns at the batch price."""
    return turns * turn_cost(model) * (1 - discount)


if __name__ == "__main__":
    print("Example list prices, checked 2026-12-19, see research.md")
    print(f"One turn = {PREFIX_TOKENS:,} prefix tokens + {OUTPUT_TOKENS} output tokens\n")
    for model in PRICES["models"]:
        for label, cached in (("uncached", False), ("warm cache", True)):
            cost = turn_cost(model, cached)
            print(f"{model}, {label}: ${cost:.6f} per turn")
            for provider, hourly in PRICES["gpu_hourly"].items():
                turns = breakeven_turns_per_day(hourly, cost)
                print(f"  break-even vs {provider} H100 at ${hourly}/h: {turns:,.0f} turns/day")

    turns = 10_000
    standard = turns * turn_cost("Sonnet 5.5")
    print(f"\nBatch: {turns:,} Sonnet 5.5 turns cost ${standard:,.2f} standard, "
          f"${batch_cost('Sonnet 5.5', turns):,.2f} at the 50% batch price")

    print("\nCaveats:")
    print("- Not like-for-like: the GPU would run a self-hosted open model, not Claude.")
    print("- Ignores ops time and idle hours.")
    print("- Throughput is not measured: one GPU may not serve the break-even volume.")
