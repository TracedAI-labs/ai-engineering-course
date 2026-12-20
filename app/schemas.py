"""Argument schemas for the rebooking agent's tools."""
from pydantic import BaseModel, Field


class RebookArgs(BaseModel):
    """Arguments for rebook, validated before the tool runs."""

    booking_ref: str = Field(
        pattern=r"^[A-Z0-9]{6}$",
        description="Booking record locator: 6 uppercase letters or digits, e.g. PPX7Q2.",
    )
    flight: str = Field(
        pattern=r"^PP[0-9]{3}$",
        description="Flight number to move the booking to: PP plus 3 digits, e.g. PP226.",
    )
    seat: str = Field(
        pattern=r"^[0-9]{1,2}[A-F]$",
        description="Seat to assign: row number (1-2 digits) plus a letter A-F, e.g. 9A.",
    )
