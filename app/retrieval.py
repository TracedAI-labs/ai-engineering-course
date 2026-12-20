"""Keyword search (BM25) over the policy documents in data/policies."""
import string
from pathlib import Path

import yaml
from rank_bm25 import BM25Okapi

POLICY_DIR = Path(__file__).resolve().parent.parent / "data" / "policies"
CHUNKS, INDEX = [], None  # filled by reload()


def tokenize(text: str) -> list[str]:
    return text.lower().translate(str.maketrans("", "", string.punctuation)).split()


def read_doc(path: Path) -> tuple[dict, str]:
    _, front, body = path.read_text().split("---", 2)
    return yaml.safe_load(front), body.strip()


def load_chunks(policy_dir: Path = POLICY_DIR) -> list[dict]:
    chunks = []
    for path in sorted(Path(policy_dir).glob("*.md")):
        meta, body = read_doc(path)
        if meta.get("status") == "retired":  # superseded versions stay on disk but are not searched
            continue
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip() and not p.strip().startswith("#")]
        for n, text in enumerate(paragraphs, 1):
            chunks.append({"chunk_id": f"{meta['id']}#{n}", "doc_id": meta["id"],
                           "version": meta["version"], "text": text})
    return chunks


def reload(policy_dir: Path = POLICY_DIR) -> None:
    """Rebuild CHUNKS and INDEX from the documents on disk."""
    global CHUNKS, INDEX
    CHUNKS = load_chunks(policy_dir)
    INDEX = BM25Okapi([tokenize(c["text"]) for c in CHUNKS])


def retrieve(query: str, k: int = 3) -> list[dict]:
    """Return the k best-matching chunks: chunk_id, doc_id, version, score, text."""
    tokens = tokenize(query)
    if not tokens:
        return []
    scores = INDEX.get_scores(tokens)
    best = sorted(range(len(CHUNKS)), key=lambda i: scores[i], reverse=True)[:k]
    return [{**CHUNKS[i], "score": round(float(scores[i]), 3)} for i in best if scores[i] > 0]


reload()
