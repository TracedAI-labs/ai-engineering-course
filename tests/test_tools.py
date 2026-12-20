"""Tests for the rebooking tools; no model involved."""
import copy

import pytest

from app import flights
from app.tools import get_flight_status, rebook, search_flights


@pytest.fixture(autouse=True)
def restore_fake_data():
    saved = copy.deepcopy((flights.FLIGHTS, flights.BOOKINGS))
    yield
    for live, original in zip((flights.FLIGHTS, flights.BOOKINGS), saved):
        live.clear()
        live.update(original)


def test_status_is_plain_word():
    assert get_flight_status.invoke({"flight": "PP418"}) == "cancelled"


def test_search_paris_lisbon_tomorrow():
    query = {"origin": "Paris", "destination": "Lisbon", "date": "tomorrow"}
    found = search_flights.invoke(query)
    assert [f["flight"] for f in found] == ["PP422", "PP426"]


def test_rebook_moves_booking_and_refuses_taken_seat():
    args = {"booking_ref": "PX7Q2L", "flight": "PP422", "seat": "14C"}
    assert "Confirmed" in rebook.invoke(args)
    assert flights.BOOKINGS["PX7Q2L"]["flight"] == "PP422"
    assert flights.BOOKINGS["PX7Q2L"]["seat"] == "14C"
    assert "not available" in rebook.invoke(args)


def test_data_is_restored_between_tests():
    assert flights.BOOKINGS["PX7Q2L"]["flight"] == "PP418"
    assert "14C" in flights.FLIGHTS["PP422"]["free_seats"]
