"""Leakage checks for the model lab splits: nothing may sit on both sides."""
import json
import runpy
from pathlib import Path

import pytest

LAB = Path(__file__).parent.parent / "model_lab"


@pytest.fixture(scope="module")
def splits():
    # Re-run the pipeline so the test always checks the current SPLIT setting.
    runpy.run_path(str(LAB / "01_data.py"), run_name="__main__")

    def load(name):
        return [json.loads(line) for line in (LAB / "data" / name).read_text().splitlines()]

    return load("train.jsonl"), load("eval.jsonl")


def test_no_text_in_both_splits(splits):
    train, evals = splits
    assert not {r["text"] for r in train} & {r["text"] for r in evals}


def test_no_event_in_both_splits(splits):
    train, evals = splits
    assert not {r["event"] for r in train} & {r["event"] for r in evals}
