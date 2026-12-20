"""Knowledge tools for the agent: policy search (BM25) and partner routes (flight graph)."""
from langchain.tools import tool

from app.kg import partner_route
from app.retrieval import retrieve


@tool
def search_policies(query: str) -> list[dict]:
    """Search Paperplane Air policy documents: fare rules, disruption waivers, lounge access and baggage policy.

    Use it before quoting any policy. Returns the best-matching chunks with their chunk ids.
    Not for booking lookups: use get_booking for those.
    """
    return [{"chunk_id": r["chunk_id"], "text": r["text"]} for r in retrieve(query)]


@tool
def find_partner_route(origin: str, dest: str, arrive_by: str) -> list[list[dict]]:
    """Find partner-airline itineraries with at most one connection that arrive in time.

    origin and dest are airport codes, e.g. CDG, MAD, OPO, LIS. arrive_by is a local time, "HH:MM".
    Returns itineraries, earliest arrival first, each a list of flight legs; empty if there is none.
    """
    return partner_route(origin.upper(), dest.upper(), arrive_by)
