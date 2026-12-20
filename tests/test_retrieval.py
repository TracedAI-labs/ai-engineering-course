"""Tests for BM25 retrieval over the policy docs; no network."""
from app.retrieval import retrieve


def test_flx2_query_finds_fr7():
    results = retrieve("What are the rules for fare code FLX2?")
    assert results and results[0]["doc_id"] == "FR-7"


def test_empty_query_returns_nothing():
    assert retrieve("") == []


def test_results_carry_chunk_id_doc_id_and_version():
    results = retrieve("strike waiver rebooking")
    assert results
    for r in results:
        assert r["chunk_id"].startswith(r["doc_id"] + "#")
        assert r["version"]
