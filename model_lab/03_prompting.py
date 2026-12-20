"""Lesson 18: same model, same messages, three prompts. Toy numbers on 10 invented messages."""
from classify import ask, load, variants

def main():
    train, evals = load("train.jsonl"), load("eval.jsonl")
    print(f"TOY - {len(evals)} invented eval messages, not real results")
    print(f"{'variant':<22}{'accuracy':>9}{'avg in':>9}{'avg out':>9}")
    for name, system in variants(train).items():
        results = [ask(system, r["text"]) for r in evals]
        hits = sum(res["reply"].strip() == r["intent"] for res, r in zip(results, evals))
        n = len(evals)
        avg_in = sum(res["input_tokens"] for res in results) / n
        avg_out = sum(res["output_tokens"] for res in results) / n
        print(f"{name:<22}{hits / n:>9.0%}{avg_in:>9.1f}{avg_out:>9.1f}")

if __name__ == "__main__":
    main()
