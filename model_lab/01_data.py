"""Toy data pipeline: validate -> mask -> dedupe -> split -> version. Shows a mechanism, not real results."""
import hashlib, json, random, re
from pathlib import Path

SPLIT = "event"
HOLDOUT_EVENT = "storm-elka"
INTENTS = {"rebook", "refund", "baggage", "other"}
FIELDS = ("id", "text", "intent", "event")
DATA = Path(__file__).parent / "data"

def words(text):
    return set(re.findall(r"[a-z0-9']+", text.lower()))

def jaccard(a, b):
    return len(a & b) / len(a | b)

def write(name, rows):
    body = "".join(json.dumps(r) + "\n" for r in rows)
    (DATA / name).write_text(body)
    return hashlib.sha256(body.encode()).hexdigest()

def main():
    lines = (DATA / "raw_messages.jsonl").read_text().splitlines()
    rows = [json.loads(line) for line in lines if line.strip()]
    print(f"loaded            {len(rows)}")
    rows = [r for r in rows if all(isinstance(r.get(f), str) and r[f].strip() for f in FIELDS)
            and r["intent"] in INTENTS]
    print(f"valid schema      {len(rows)}")
    for r in rows:
        r["text"] = re.sub(r"\bPP[A-Z0-9]{4}\b", "[CODE]", r["text"])
    print(f"codes masked in   {sum('[CODE]' in r['text'] for r in rows)}")
    exact = list({r["text"]: r for r in reversed(rows)}.values())[::-1]  # keep first of each text
    print(f"no exact dupes    {len(exact)}")
    kept = []
    for r in exact:
        if all(jaccard(words(r["text"]), words(k["text"])) < 0.7 for k in kept):
            kept.append(r)
    print(f"no near dupes     {len(kept)}")
    if SPLIT == "row":
        order = list(range(len(kept)))
        random.Random(0).shuffle(order)
        held = set(order[:round(0.2 * len(kept))])
    else:
        held = {i for i, r in enumerate(kept) if r["event"] == HOLDOUT_EVENT}
    train = [r for i, r in enumerate(kept) if i not in held]
    evals = [r for i, r in enumerate(kept) if i in held]
    version = {"data_version": 12, "fare_rules_version": 4, "split": SPLIT,
               "counts": {"train": len(train), "eval": len(evals)},
               "sha256": {"train": write("train.jsonl", train), "eval": write("eval.jsonl", evals)}}
    (DATA / "VERSION.json").write_text(json.dumps(version, indent=2) + "\n")
    print(f"split={SPLIT:<5}       train {len(train)} / eval {len(evals)}")

if __name__ == "__main__":
    main()
