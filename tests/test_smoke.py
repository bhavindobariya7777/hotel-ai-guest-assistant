from app.assistant import create_state, _cancel_kind, route_intent

def test_initial_state_is_inactive():
    state = create_state()
    assert state["booking_active"] is False
    assert state["request_active"] is False
    assert state["pending_flow"] is None

def test_cancel_commands():
    assert _cancel_kind("Cancel Booking") == "booking"
    assert _cancel_kind("cancel my request") == "guest_request"
    assert _cancel_kind("cancel") == "any"
    assert _cancel_kind("hello") is None

def test_route_defaults_to_general():
    assert route_intent({}) == "general"
