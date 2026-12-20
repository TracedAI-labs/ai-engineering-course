"""A small knowledge graph of flights: which partner routes arrive in time."""
from itertools import product

import networkx as nx

PARTNERS = {"AB": "Aerolinea Brisa", "NG": "Northgull"}  # XX is not a partner
MIN_CONNECT = 30  # minutes between landing and the next departure
FLIGHTS = [  # flight, origin, destination, dep, arr (local times)
    ("AB101", "CDG", "MAD", "05:50", "07:20"),
    ("AB450", "MAD", "LIS", "07:55", "08:10"),
    ("AB460", "MAD", "LIS", "09:30", "09:45"),  # same route, too late for 09:00
    ("NG220", "CDG", "OPO", "06:10", "07:30"),
    ("NG610", "OPO", "LIS", "07:50", "08:50"),  # too tight after NG220
    ("NG615", "OPO", "LIS", "08:40", "09:40"),
    ("XX77", "CDG", "MAD", "05:15", "06:45"),
    ("XX78", "MAD", "LIS", "07:30", "07:50"),  # lands first, but not a partner
]
G = nx.MultiDiGraph()
for flight, origin, dest, dep, arr in FLIGHTS:
    G.add_edge(origin, dest, flight=flight, carrier=flight[:2], dep=dep, arr=arr)


def minutes(hhmm: str) -> int:
    return int(hhmm[:2]) * 60 + int(hhmm[3:])


def partner_route(origin: str, dest: str, arrive_by: str, max_connections: int = 1) -> list[list[dict]]:
    """Itineraries (lists of legs) on partner carriers only, earliest arrival first."""
    found = []
    # all_simple_paths repeats a node path once per parallel flight, so dedupe, then try every flight
    paths = {tuple(p) for p in nx.all_simple_paths(G, origin, dest, cutoff=max_connections + 1)}
    for path in paths:
        hops = list(zip(path, path[1:]))
        for legs in product(*(G[u][v].values() for u, v in hops)):
            waits = [minutes(b["dep"]) - minutes(a["arr"]) for a, b in zip(legs, legs[1:])]
            if (all(leg["carrier"] in PARTNERS for leg in legs) and all(w >= MIN_CONNECT for w in waits)
                    and legs[-1]["arr"] <= arrive_by):
                found.append([{"from": u, "to": v, **leg} for (u, v), leg in zip(hops, legs)])
    return sorted(found, key=lambda legs: legs[-1]["arr"])
