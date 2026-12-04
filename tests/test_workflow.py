from app.assistant import _classify, process_message

def test_faq_interrupt_keeps_booking_flow_active():
    state = {"booking_active": True, "booking_details": {"check_in": "2027-01-15"}}
    assert _classify("What time is breakfast?", state) == "faq"

def test_cancel_booking_does_not_need_gemini():
    state = {
        "booking_active": True,
        "booking_details": {"check_in": "2027-01-15"},
        "pending_flow": "booking",
    }
    result = process_message("cancel booking", state)
    assert result["booking_active"] is False
    assert result["booking_details"] == {}
    assert "cancelled" in result["response"].lower()
