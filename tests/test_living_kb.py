"""Tests for publishing a new policy version; works on a temporary copy, no network."""
import shutil
from datetime import date, timedelta
from pathlib import Path

import pytest

from app import retrieval
from app.knowledge_tools import search_policies
from scripts.publish_policy import publish

DRAFT = Path(__file__).resolve().parent.parent / "drafts" / "fr-7-v15.md"
QUESTION = "How many hours to rebook an FLX2 fare after a cancellation?"


@pytest.fixture
def policy_dir(tmp_path):
    copy = shutil.copytree(retrieval.POLICY_DIR, tmp_path / "policies")
    retrieval.reload(copy)
    yield copy
    retrieval.reload()  # point the shared index back at data/policies


def test_publish_replaces_the_old_version_in_the_index(policy_dir):
    before = max(c["version"] for c in retrieval.CHUNKS if c["doc_id"] == "FR-7")
    old_path = next(p for p in policy_dir.glob("*.md")
                    if retrieval.read_doc(p)[0]["id"] == "FR-7" and retrieval.read_doc(p)[0]["status"] == "active")
    new_path = publish("FR-7", DRAFT, policy_dir)

    versions = {c["version"] for c in retrieval.CHUNKS if c["doc_id"] == "FR-7"}
    assert versions == {before + 1}  # no chunk of the old version remains
    new_meta, _ = retrieval.read_doc(new_path)
    assert (new_meta["status"], new_meta["effective_from"]) == ("active", date.today())
    old_meta, old_body = retrieval.read_doc(old_path)  # retired, not deleted
    assert (old_meta["status"], old_meta["effective_to"]) == ("retired", date.today() - timedelta(days=1))
    assert old_meta["owner"] == new_meta["owner"] and old_body  # same owner, old text kept


def test_search_returns_the_new_rebooking_window(policy_dir):
    publish("FR-7", DRAFT, policy_dir)
    found = str(search_policies.invoke({"query": QUESTION}))
    assert "72 hours" in found and "48 hours" not in found
