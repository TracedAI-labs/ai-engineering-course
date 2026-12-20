"""One question, two lookups: BM25 over the policy docs, then the flight graph. No model call.

Run from the project root: python -m scripts.route_demo
"""
from app.kg import PARTNERS, partner_route
from app.retrieval import retrieve

QUESTION = "Which partner can get me from Paris to Lisbon by 09:00 with one connection?"


def main() -> None:
    print(f"QUESTION -> {QUESTION}\n")
    print("BM25 top 3 (text search):")
    for r in retrieve(QUESTION, k=3):
        print(f"  {r['chunk_id']}  score={r['score']}  {r['text']}")

    print("\nKnowledge graph (CDG to LIS, arrive by 09:00, at most 1 connection):")
    routes = partner_route("CDG", "LIS", "09:00", max_connections=1)
    if not routes:
        print("  No partner route.")
    for legs in routes:
        print(f"  {PARTNERS[legs[0]['carrier']]} ({legs[0]['carrier']}), arrives {legs[-1]['arr']}")
        for leg in legs:
            print(f"    {leg['flight']}  {leg['from']} {leg['dep']} -> {leg['to']} {leg['arr']}")


if __name__ == "__main__":
    main()
