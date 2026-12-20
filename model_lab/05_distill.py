"""Lesson 20: distillation. A big teacher labels the data, a tiny student learns from those labels."""
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from classify import ask, few_shot_system, load

IN_PRICE, OUT_PRICE = 0.10, 0.50                      # Haiku 5.5, $ per million tokens
NEW = "Volcanic ash closed the airport, what now?"

def main():
    train, evals = load("train.jsonl"), load("eval.jsonl")
    system = few_shot_system(train)
    train_texts, eval_texts = [r["text"] for r in train], [r["text"] for r in evals]
    truth = [r["intent"] for r in evals]

    # Teacher: the few-shot prompt labels every train text; the human "intent" field is never read here.
    taught = [ask(system, t) for t in train_texts]
    teacher_eval = [ask(system, t) for t in eval_texts]
    calls = taught + teacher_eval
    timed = [c["seconds"] for c in calls if "seconds" in c]   # lesson 18 cache entries have no timing
    teacher_ms = 1000 * sum(timed) / len(timed) if timed else float("nan")
    tokens_in, tokens_out = (sum(c[k] for c in calls) / len(calls) for k in ("input_tokens", "output_tokens"))
    teacher_cost = 1000 * (tokens_in * IN_PRICE + tokens_out * OUT_PRICE) / 1e6
    teacher_acc = sum(c["reply"].strip() == y for c, y in zip(teacher_eval, truth)) / len(truth)

    # Student: word statistics + a linear model, trained only on what the teacher said.
    student = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000))
    student.fit(train_texts, [c["reply"].strip() for c in taught])
    start = time.perf_counter()
    predicted = student.predict(eval_texts)
    student_ms = 1000 * (time.perf_counter() - start) / len(eval_texts)
    student_acc = sum(p == y for p, y in zip(predicted, truth)) / len(truth)

    print(f"TOY - {len(train)} teacher-labelled messages, scored on {len(evals)} human-labelled ones")
    print(f"{'model':<10}{'accuracy':>9}{'ms/msg':>10}{'$/1k msgs':>11}")
    print(f"{'teacher':<10}{teacher_acc:>9.0%}{teacher_ms:>10.1f}{teacher_cost:>11.4f}")
    print(f"{'student':<10}{student_acc:>9.0%}{student_ms:>10.3f}{0:>11.4f}")
    print(f"\n{NEW!r}\n  teacher: {ask(system, NEW)['reply'].strip()}\n  student: {student.predict([NEW])[0]}")

if __name__ == "__main__":
    main()
