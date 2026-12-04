"""Minimal Meta WhatsApp Cloud API text sender."""
import requests
from app.config import settings

def send_text_message(to: str, message: str) -> dict:
    if not settings.whatsapp_access_token or not settings.whatsapp_phone_number_id:
        raise RuntimeError("WhatsApp API credentials are not configured.")
    url = f"https://graph.facebook.com/{settings.whatsapp_api_version}/{settings.whatsapp_phone_number_id}/messages"
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {settings.whatsapp_access_token}"},
        json={"messaging_product":"whatsapp","to":to,"type":"text","text":{"body":message}},
        timeout=15,
    )
    if not response.ok:
        # Do not include authorization headers or tokens in error messages.
        raise RuntimeError(f"WhatsApp API request failed with HTTP {response.status_code}.")
    return response.json()
