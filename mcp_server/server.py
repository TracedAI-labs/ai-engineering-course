"""Paperplane Air reservations as an MCP server (stdio). Stdout is the protocol: log to stderr."""
import logging
import sys
from pathlib import Path
from typing import Annotated

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.mcpserver import MCPServer  # noqa: E402

from app.flights import BOOKINGS, FLIGHTS, booking_details  # noqa: E402
from app.schemas import RebookArgs  # noqa: E402

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger("paperplane-reservations")
server = MCPServer("paperplane-reservations")
FIELDS = RebookArgs.model_fields  # same patterns and descriptions as the in-process tool


@server.tool()
def get_booking(record_locator: str) -> dict:
    """Look up a booking by its record locator: passenger, fare, seat, connection, flight route and times."""
    return booking_details(record_locator)


@server.tool()
def search_flights(origin: str, destination: str, date: str) -> list[dict]:
    """Find flights by origin, destination and date (YYYY-MM-DD)."""
    route = (origin.lower(), destination.lower(), date)
    return [{"flight": number, **f} for number, f in FLIGHTS.items()
            if (f["origin"].lower(), f["destination"].lower(), f["date"]) == route]


@server.tool()
def rebook(
    booking_ref: Annotated[str, FIELDS["booking_ref"]],
    flight: Annotated[str, FIELDS["flight"]],
    seat: Annotated[str, FIELDS["seat"]],
) -> str:
    """Move a booking to another flight and seat, if that seat is free."""
    if booking_ref not in BOOKINGS:
        return f"Booking {booking_ref} not found."
    if flight not in FLIGHTS or seat not in FLIGHTS[flight]["free_seats"]:
        return f"Seat {seat} is not available on {flight}."
    FLIGHTS[flight]["free_seats"].remove(seat)
    BOOKINGS[booking_ref].update(flight=flight, seat=seat)
    log.info("rebooked %s to %s seat %s", booking_ref, flight, seat)
    return f"Confirmed: {BOOKINGS[booking_ref]['passenger']} ({booking_ref}) is now on {flight}, seat {seat}."


if __name__ == "__main__":
    server.run("stdio")
