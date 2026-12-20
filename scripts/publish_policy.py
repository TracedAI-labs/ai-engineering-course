"""Publish a new version of a policy: add the new file, retire the old one, rebuild the index.

Run from the project root: python -m scripts.publish_policy FR-7 drafts/fr-7-v15.md
This changes the files in data/policies. The old version is kept, marked retired.
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import yaml

from app import retrieval


def write_doc(path: Path, meta: dict, body: str) -> None:
    path.write_text(f"---\n{yaml.safe_dump(meta, sort_keys=False)}---\n{body.strip()}\n")


def publish(policy_id: str, new_body_file, policy_dir=retrieval.POLICY_DIR) -> Path:
    """Publish new_body_file as the next version of policy_id and return the new file's path."""
    policy_dir = Path(policy_dir)
    docs = [(path, *retrieval.read_doc(path)) for path in sorted(policy_dir.glob("*.md"))]
    active = [d for d in docs if d[1]["id"] == policy_id and d[1].get("status") == "active"]
    if len(active) != 1:
        raise ValueError(f"Expected one active document with id {policy_id}, found {len(active)}.")
    old_path, old_meta, old_body = active[0]
    old_version, today = old_meta["version"], date.today()

    stem = re.sub(r"-v\d+$", "", old_path.stem)  # fare-rules-flex-v15 -> fare-rules-flex
    new_path = policy_dir / f"{stem}-v{old_version + 1}.md"
    new_meta = {**old_meta, "version": old_version + 1, "status": "active",
                "effective_from": today, "effective_to": None}
    write_doc(new_path, new_meta, Path(new_body_file).read_text())
    # Retire, never delete: the old text stays on disk for audit.
    write_doc(old_path, {**old_meta, "status": "retired", "effective_to": today - timedelta(days=1)}, old_body)

    retrieval.reload(policy_dir)
    stale = [c["chunk_id"] for c in retrieval.CHUNKS if c["doc_id"] == policy_id and c["version"] == old_version]
    if stale:
        raise RuntimeError(f"Old version {old_version} is still in the index: {stale}")
    return new_path


def main() -> None:
    if len(sys.argv) not in (3, 4):
        sys.exit("Usage: python -m scripts.publish_policy POLICY_ID NEW_BODY_FILE [POLICY_DIR]")
    new_path = publish(*sys.argv[1:])
    meta, _ = retrieval.read_doc(new_path)
    print(f"Published {meta['id']} v{meta['version']} as {new_path.name}; "
          f"v{meta['version'] - 1} is retired and out of the index.")


if __name__ == "__main__":
    main()
