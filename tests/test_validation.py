"""Tests for tool-argument validation and booking lookup; no model involved."""
from langchain_core.messages import AIMessage, ToolMessage

from app.agent import tools
from app.tools import get_booking


def test_bad_seat_comes_back_as_error_tool_message():
    call = {
        "name": "rebook",
        "args": {"booking_ref": "PPX7Q2", "flight": "PP226", "seat": "99Z"},
        "id": "call_1",
    }
    result = tools({"messages": [AIMessage(content="", tool_calls=[call])]})
    (message,) = result["messages"]
    assert isinstance(message, ToolMessage)
    assert message.status == "error"
    assert message.tool_call_id == "call_1"
    assert "seat" in message.content


def test_get_booking_shows_connection():
    booking = get_booking.invoke({"record_locator": "PPX7Q2"})
    assert booking["flight"] == "PP214"
    assert booking["origin"] == "Lisbon"
    assert booking["date"] == "2026-12-21"
    assert "PP518" in booking["connection"]
