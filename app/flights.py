"""Flight data and lookup for Paperplane Air."""
from datetime import date, timedelta

TODAY = date.today().isoformat()
TOMORROW = (date.today() + timedelta(days=1)).isoformat()
LIS_AMS = {"origin": "Lisbon", "destination": "Amsterdam", "date": "2026-12-21"}

# Status codes are stored raw, as the airline system would return them.
STATUS_WORDS = {"C": "cancelled", "S": "scheduled"}
FLIGHTS = {
    "PP418": {
        "origin": "Paris", "destination": "Lisbon", "date": TODAY,
        "depart": None, "arrive": None, "status": "C", "free_seats": [],
    },
    "PP422": {
        "origin": "Paris", "destination": "Lisbon", "date": TOMORROW,
        "depart": "06:40", "arrive": "08:15", "status": "S",
        "free_seats": ["14A", "14C"],
    },
    "PP426": {
        "origin": "Paris", "destination": "Lisbon", "date": TOMORROW,
        "depart": "12:10", "arrive": "13:45", "status": "S",
        "free_seats": ["22A"],
    },
    "PP214": {**LIS_AMS, "depart": None, "arrive": None, "status": "C", "free_seats": []},
    "PP226": {**LIS_AMS, "depart": "13:20", "arrive": "17:55", "status": "S",
              "free_seats": ["9A", "9C", "2A"]},  # 2A is Business
    "PP230": {**LIS_AMS, "depart": "18:05", "arrive": "22:40", "status": "S",
              "free_seats": ["12A", "12B", "12C", "12D"]},
    "PP207": {
        "origin": "Lisbon", "destination": "Toronto", "date": TODAY,
        "depart": None, "arrive": None, "status": "C", "free_seats": [],
    },
    "PP209": {
        "origin": "Lisbon", "destination": "Toronto", "date": TOMORROW,
        "depart": "11:30", "arrive": "14:35", "status": "S",
        "free_seats": ["18A", "18C"],
    },
}

BOOKINGS = {
    "PX7Q2L": {
        "passenger": "Alex Demo", "flight": "PP418",
        "fare": "Basic", "seat": None,
    },
    "PPX7Q2": {"passenger": "Sam Sample", "flight": "PP214", "fare": "Economy", "seat": None,
               "connection": "PP518 to Nairobi, departs 21:15"},
    "FLX207": {"passenger": "Pat Example", "flight": "PP207", "fare": "FLX2", "seat": None},
}


def cabin_of(seat: str) -> str:
    """Rows 1-4 are Business, every other row is Economy."""
    return "Business" if int(seat[:-1]) <= 4 else "Economy"


def booking_details(record_locator: str) -> dict:
    """A booking plus its booked flight's route, date and times."""
    booking = BOOKINGS.get(record_locator)
    if booking is None:
        return {"error": f"Booking {record_locator} not found."}
    flight = FLIGHTS.get(booking["flight"], {})
    return {**booking, **{k: flight.get(k) for k in ("origin", "destination", "date", "depart", "arrive")}}
