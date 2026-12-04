"""Small parameterized persistence helpers for the local MVP."""
import json
from app.database import get_db_connection

def _run(sql: str, params: tuple = (), *, fetch: bool = False):
    connection = get_db_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, params)
        result = cursor.fetchall() if fetch else cursor.lastrowid
        if not fetch:
            connection.commit()
        return result
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        connection.close()

def get_or_create_guest(phone_number: str, name: str | None = None) -> int:
    _run("INSERT INTO guests (phone_number, name) VALUES (%s,%s) ON DUPLICATE KEY UPDATE name=COALESCE(VALUES(name),name)", (phone_number, name))
    rows = _run("SELECT id FROM guests WHERE phone_number=%s", (phone_number,), fetch=True)
    return int(rows[0]["id"])

def get_or_create_conversation(guest_id: int) -> int:
    rows = _run("SELECT id FROM conversations WHERE guest_id=%s AND status='active' ORDER BY id DESC LIMIT 1", (guest_id,), fetch=True)
    if rows:
        return int(rows[0]["id"])
    return int(_run("INSERT INTO conversations (guest_id,conversation_state) VALUES (%s,%s)", (guest_id, json.dumps({}))))

def save_message(conversation_id: int, direction: str, message: str, whatsapp_message_id: str | None = None, status: str = "received"):
    return _run(
        "INSERT INTO messages (conversation_id,direction,message,whatsapp_message_id,status) VALUES (%s,%s,%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)",
        (conversation_id, direction, message, whatsapp_message_id, status),
    )

def save_conversation_state(conversation_id: int, state: dict):
    durable = {key: state.get(key) for key in ("booking_details","booking_active","request_details","request_active","pending_flow")}
    _run("UPDATE conversations SET conversation_state=%s WHERE id=%s", (json.dumps(durable), conversation_id))

def load_conversation_state(conversation_id: int) -> dict:
    rows = _run("SELECT conversation_state FROM conversations WHERE id=%s", (conversation_id,), fetch=True)
    if not rows:
        return {}
    value = rows[0]["conversation_state"]
    return json.loads(value) if isinstance(value, str) else (value or {})

def save_booking_lead(conversation_id: int, lead: dict) -> int:
    return int(_run(
        "INSERT INTO booking_leads (conversation_id,check_in,check_out,guests,room_type) VALUES (%s,%s,%s,%s,%s)",
        (conversation_id, lead["check_in"], lead["check_out"], lead["guests"], lead["room_type"]),
    ))

def get_department(name: str):
    rows = _run("SELECT id,name,contact_number FROM departments WHERE name=%s AND is_active=1", (name,), fetch=True)
    return rows[0] if rows else None

def save_guest_request(conversation_id: int, request: dict) -> int:
    department = get_department(request.get("department", "Front Desk"))
    if not department:
        raise RuntimeError("The requested department is not configured.")
    return int(_run(
        "INSERT INTO guest_requests (conversation_id,department_id,room_number,request_message) VALUES (%s,%s,%s,%s)",
        (conversation_id, department["id"], request["room_number"], request["request"]),
    ))

def create_notification(department_id: int, recipient_number: str | None, message: str, *, guest_request_id: int | None = None, booking_lead_id: int | None = None):
    if (guest_request_id is None) == (booking_lead_id is None):
        raise ValueError("Exactly one source record ID must be supplied.")
    return int(_run(
        "INSERT INTO notifications (department_id,guest_request_id,booking_lead_id,recipient_number,message) VALUES (%s,%s,%s,%s,%s)",
        (department_id, guest_request_id, booking_lead_id, recipient_number, message),
    ))
