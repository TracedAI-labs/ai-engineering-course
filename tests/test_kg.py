"""Tests for the flight knowledge graph; no network."""
from app.kg import PARTNERS, partner_route


def flights(routes):
    return [[leg["flight"] for leg in legs] for legs in routes]


def test_only_the_ab_route_reaches_lisbon_by_nine():
    routes = partner_route("CDG", "LIS", "09:00")
    assert flights(routes) == [["AB101", "AB450"]]
    assert routes[0][0] == {"from": "CDG", "to": "MAD", "flight": "AB101", "carrier": "AB",
                            "dep": "05:50", "arr": "07:20"}


def test_later_deadline_adds_the_late_routes_in_arrival_order():
    routes = partner_route("CDG", "LIS", "10:00")
    assert flights(routes) == [["AB101", "AB450"], ["NG220", "NG615"], ["AB101", "AB460"]]


def test_non_partner_carriers_are_never_returned():
    for legs in partner_route("CDG", "LIS", "23:59"):
        assert all(leg["carrier"] in PARTNERS for leg in legs)


def test_tight_connection_is_rejected():
    assert ["NG220", "NG610"] not in flights(partner_route("CDG", "LIS", "23:59"))  # 20 minutes


def test_no_direct_flight_without_a_connection():
    assert partner_route("CDG", "LIS", "09:00", max_connections=0) == []
