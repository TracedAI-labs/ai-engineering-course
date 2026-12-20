"""Tests for the skill index and loader; no model involved."""
from app.agent import TOOLS
from app.skills import load_skill, skill_index


def test_index_has_name_and_description_only():
    assert skill_index().startswith("rebook-cancelled-flight: ")
    assert "90 minutes" not in skill_index()


def test_load_skill_returns_body_without_frontmatter():
    body = load_skill.invoke({"name": "rebook-cancelled-flight"})
    assert "90 minutes" in body and not body.startswith("---")
    assert "load_skill" in TOOLS
