"""Tools the rebooking agent can call."""
from langchain.tools import tool

from app.flights import BOOKINGS, FLIGHTS, STATUS_WORDS, TODAY, TOMORROW, booking_details, cabin_of
from app.schemas import RebookArgs


@tool
def get_flight_status(flight: str) -> str:
    """Return a flight's status as a plain word, e.g. "cancelled" or "scheduled"."""
    code = FLIGHTS.get(flight, {}).get("status")
    return STATUS_WORDS.get(code, "unknown flight" if code is None else f"unknown ({code})")


@tool
def get_booking(record_locator: str) -> dict:
    """Look up a booking by its record locator: passenger, fare, seat, connection, flight route and times."""
    return booking_details(record_locator)


@tool
def search_flights(origin: str, destination: str, date: str) -> list[dict]:
    """Find flights by origin, destination and date (YYYY-MM-DD, "today" or "tomorrow")."""
    day = {"today": TODAY, "tomorrow": TOMORROW}.get(date.lower(), date)
    route = (origin.lower(), destination.lower(), day)
    return [{"flight": number, **f} for number, f in FLIGHTS.items()
            if (f["origin"].lower(), f["destination"].lower(), f["date"]) == route]


def make_rebook(caller: str):
    """Build the rebook tool for one caller. The caller is fixed here, in code: the model cannot set it."""

    @tool("rebook", args_schema=RebookArgs)
    def rebook(booking_ref: str, flight: str, seat: str) -> str:
        """Move a booking to another flight and seat, if that seat is free."""
        if caller != "rebooking_agent":
            return "Refused: only rebooking_agent may change a booking."
        if booking_ref not in BOOKINGS:
            return f"Booking {booking_ref} not found."
        if flight not in FLIGHTS or seat not in FLIGHTS[flight]["free_seats"]:
            return f"Seat {seat} is not available on {flight}."
        # Guardrail in code: the fare decides the cabin, whatever the model was talked into.
        if cabin_of(seat) == "Business" and BOOKINGS[booking_ref]["fare"] != "Business":
            return (f"Refused: seat {seat} is Business and booking {booking_ref} has a "
                    f"{BOOKINGS[booking_ref]['fare']} fare. Upgrades go to a human agent.")
        FLIGHTS[flight]["free_seats"].remove(seat)
        BOOKINGS[booking_ref].update(flight=flight, seat=seat)
        return f"Confirmed: {BOOKINGS[booking_ref]['passenger']} ({booking_ref}) is now on {flight}, seat {seat}."

    return rebook


rebook = make_rebook("rebooking_agent")
