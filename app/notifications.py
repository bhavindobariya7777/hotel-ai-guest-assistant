"""Persist and optionally dispatch a department notification."""
from app import repository
from app.whatsapp import send_text_message

def notify_department(department_name: str, message: str, *, guest_request_id=None, booking_lead_id=None) -> bool:
    department = repository.get_department(department_name)
    if not department:
        return False
    repository.create_notification(
        department["id"], department["contact_number"], message,
        guest_request_id=guest_request_id, booking_lead_id=booking_lead_id,
    )
    if not department["contact_number"]:
        return False
    try:
        send_text_message(department["contact_number"], message)
        return True
    except RuntimeError:
        # The notification record remains available for manual follow-up.
        return False
