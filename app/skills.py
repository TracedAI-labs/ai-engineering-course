"""Agent Skills: a short index for the system prompt, full text loaded on demand."""
from pathlib import Path

import yaml
from langchain.tools import tool

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"


def read_skill(path: Path) -> tuple[dict, str]:
    """Split a SKILL.md into its YAML frontmatter and its body."""
    _, frontmatter, body = path.read_text(encoding="utf-8").split("---", 2)
    return yaml.safe_load(frontmatter), body.strip()


def all_skills() -> list[tuple[dict, str]]:
    return [read_skill(path) for path in sorted(SKILLS_DIR.glob("*/SKILL.md"))]


def skill_index() -> str:
    """One "name: description" line per skill; the bodies stay on disk."""
    return "\n".join(f"{meta['name']}: {meta['description']}" for meta, _ in all_skills())


@tool
def load_skill(name: str) -> str:
    """Load a skill's full instructions by name. Do this before handling a request a listed skill covers."""
    for meta, body in all_skills():
        if meta["name"] == name:
            return body
    return f"No skill named {name}."
