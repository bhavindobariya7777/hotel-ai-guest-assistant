"""Meta WhatsApp webhook endpoints for local integration testing.

This first webhook scaffold intentionally does not claim durable processing.
Before real guest traffic, connect per-guest state and records to the repository,
add atomic deduplication, and move work to a durable queue.
"""
import hashlib
import hmac

from fastapi import FastAPI, Request, BackgroundTasks, HTTPException
from fastapi.responses import PlainTextResponse

from app.config import settings
from app.assistant import process_message, create_state
from app.whatsapp import send_text_message

app = FastAPI(title="Hotel AI Guest Assistant", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/webhook")
def verify_webhook(
    mode: str = "",
    verify_token: str = "",
    challenge: str = "",
):
    # Meta uses dotted query parameter names; explicit aliases are set below in the route signature.
    if mode == "subscribe" and settings.whatsapp_verify_token and hmac.compare_digest(
        verify_token, settings.whatsapp_verify_token
    ):
        return PlainTextResponse(challenge)
    raise HTTPException(status_code=403, detail="Webhook verification failed")

# FastAPI aliases for Meta's dotted query parameter names.
from fastapi import Query

app.router.routes.pop()  # Replace the initial GET route with the correctly aliased endpoint.

@app.get("/webhook")
def verify_meta_webhook(
    mode: str = Query(default="", alias="hub.mode"),
    verify_token: str = Query(default="", alias="hub.verify_token"),
    challenge: str = Query(default="", alias="hub.challenge"),
):
    if mode == "subscribe" and settings.whatsapp_verify_token and hmac.compare_digest(
        verify_token, settings.whatsapp_verify_token
    ):
        return PlainTextResponse(challenge)
    raise HTTPException(status_code=403, detail="Webhook verification failed")

def _valid_signature(raw_body: bytes, signature: str) -> bool:
    if not settings.whatsapp_app_secret or not signature.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(
        settings.whatsapp_app_secret.encode("utf-8"), raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)

async def _process_inbound(sender: str, message: str):
    # Local demo only: state is reset for each webhook event until repository integration is added.
    state = process_message(message, create_state())
    send_text_message(sender, state.get("response", "Please contact reception."))

@app.post("/webhook")
async def receive_webhook(request: Request, background_tasks: BackgroundTasks):
    raw_body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not _valid_signature(raw_body, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    if payload.get("object") != "whatsapp_business_account":
        return {"status": "ignored"}
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            metadata = value.get("metadata", {})
            if metadata.get("phone_number_id") != settings.whatsapp_phone_number_id:
                continue
            for message in value.get("messages", []):
                if message.get("type") == "text" and message.get("text", {}).get("body"):
                    background_tasks.add_task(
                        _process_inbound, message["from"], message["text"]["body"]
                    )
    return {"status": "accepted"}
