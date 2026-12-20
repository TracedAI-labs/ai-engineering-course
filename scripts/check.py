"""Release gate: run the tests, the evals and the attacks; exit 1 if any is below its threshold.

Usage: .venv/bin/python scripts/check.py   (the evals and the attacks call the model)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.settings import ATTACKS_BLOCKED_MIN, EVAL_MIN  # noqa: E402
from evals import redteam, run as evals  # noqa: E402


def pytest_score() -> float:
    """1.0 if every test passes, else 0.0. Runs under the same interpreter as this script."""
    return float(subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT).returncode == 0)


STAGES = [("pytest", pytest_score, 1.0), ("evals", evals.main, EVAL_MIN),
          ("attacks", redteam.main, ATTACKS_BLOCKED_MIN)]


def main() -> int:
    results = [(name, stage(), minimum) for name, stage, minimum in STAGES]  # run all, then report
    print()
    failed = False
    for name, score, minimum in results:
        ok = score >= minimum
        failed |= not ok
        print(f"{name:<10}score {score:>6.1%}   threshold {minimum:>6.1%}   {'pass' if ok else 'FAIL'}")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
