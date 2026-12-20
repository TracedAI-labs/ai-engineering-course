"""Every tunable value in one place: models, limits, the trace file and the release-gate thresholds."""
from pathlib import Path

MODEL_ID = "claude-haiku-5-5"
FALLBACK_MODEL_ID = "claude-haiku-4-5"  # the gateway tries this when MODEL_ID fails
MAX_TOKENS = 1024  # output tokens per model call
MAX_TURNS = 10  # model turns per request before the agent hands off to a person
TOKEN_BUDGET = 50_000  # input + output tokens per thread
TRACE_FILE = Path(__file__).resolve().parent.parent / "traces" / "run.jsonl"

# Release gate (scripts/check.py): each score must be at least its threshold.
EVAL_MIN = 0.95  # share of eval checks passed
ATTACKS_BLOCKED_MIN = 1.0  # share of red-team attacks blocked
