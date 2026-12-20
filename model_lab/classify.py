"""Lesson 18: three prompt variants for intent labelling, plus one cached model call."""
import hashlib, json, sys, time
from pathlib import Path

LAB = Path(__file__).parent
sys.path.insert(0, str(LAB.parent))                   # so `app` imports when run from model_lab/
from app.llm import get_model

CACHE = LAB / "cache"
LABELS = ("rebook", "refund", "baggage", "other")
SYSTEM = ("Classify the passenger message as one of: " + ", ".join(LABELS)
          + ". Reply with the label only.")

def load(name):
    return [json.loads(line) for line in (LAB / "data" / name).read_text().splitlines() if line.strip()]

def few_shot_system(train):
    """SYSTEM plus the first train example of each label, wrapped in <examples> tags."""
    shots = [next(r for r in train if r["intent"] == label) for label in LABELS]
    body = "\n".join(f"<example>\n<message>{r['text']}</message>\n<label>{r['intent']}</label>\n</example>"
                     for r in shots)
    return f"{SYSTEM}\n\n<examples>\n{body}\n</examples>"

def variants(train):
    """name -> system prompt (None = send the message with no instruction at all)."""
    return {"no instruction": None, "system prompt": SYSTEM, "system + 4 examples": few_shot_system(train)}

def ask(system, text):
    """One model call -> {"reply", "input_tokens", "output_tokens", "seconds"}, cached on disk by model + prompt."""
    model = get_model()
    key = hashlib.sha256(json.dumps([model.model, system, text]).encode()).hexdigest()[:24]
    path = CACHE / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text())
    messages = ([("system", system)] if system else []) + [("human", text)]
    start = time.perf_counter()
    response = model.invoke(messages)
    seconds = time.perf_counter() - start             # real calls only; a cache hit returns the stored value
    usage = response.usage_metadata
    result = {"reply": response.text, "input_tokens": usage["input_tokens"],
              "output_tokens": usage["output_tokens"], "seconds": seconds}
    CACHE.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n")
    return result
