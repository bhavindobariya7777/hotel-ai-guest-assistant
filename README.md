# Hotel AI Guest Assistant

An educational single-hotel WhatsApp guest-service chatbot built with Python, LangGraph, Google Gemini, FastAPI, MySQL, and the Meta WhatsApp Cloud API.

This repository starts with a local MVP. It answers only from configured demo hotel facts, collects booking enquiries (not confirmed reservations), and records guest service requests for staff follow-up.

> **Important:** Demo hotel information is fictional. Replace it with hotel-approved facts before any real use. Never commit secrets or real guest data. A local FastAPI background task is not a durable production queue.

## Features

- Hotel FAQ responses grounded in a small, editable fact list.
- Multi-turn booking enquiry collection with date and guest-count validation.
- Multi-turn service requests with department routing and room-number collection.
- Explicit cancellation of unfinished drafts.
- Optional MySQL persistence and WhatsApp webhook integration.
- Mocked tests that do not require live API credentials.

## Architecture

WhatsApp -> Meta Cloud API -> HTTPS webhook -> FastAPI -> MySQL repository -> LangGraph -> guest reply and staff notification.

The terminal demo runs independently: `python main.py` does not require MySQL or WhatsApp.

## Status

This is a local MVP scaffold, not a production-ready hotel operations system. See the implementation and safety notes in the documentation before connecting real guest traffic.