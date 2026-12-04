# Hotel AI Guest Assistant

A single-hotel WhatsApp guest-service chatbot built with **Python, LangGraph, Google Gemini, FastAPI, MySQL and Meta WhatsApp Cloud API**.

> **MVP warning:** Sunrise Hotel and its facts are fictional demo data. Replace them with hotel-approved facts before any real use. Booking enquiries are leads, not reservations. Saving a service request does not mean staff completed it. The webhook currently validates signatures and demonstrates text handling, but does not yet persist per-guest state or provide durable processing. Do not connect real guest traffic until the production gaps below are addressed.

## Included in this repository

- FAQ responses grounded in a small demo fact list.
- Multi-turn booking enquiry collection and basic date validation.
- Multi-turn guest service request collection and department classification.
- Cancellation of unfinished drafts.
- MySQL schema and basic parameterized repository helpers.
- WhatsApp Cloud API text sender and signed webhook endpoints.
- Terminal demo independent of MySQL and WhatsApp.
- Basic tests that do not call live external APIs.

## Architecture

```mermaid
flowchart TD
  A[Guest on WhatsApp] --> B[Meta Cloud API]
  B --> C[FastAPI webhook]
  C --> D[Verify signature and phone number ID]
  D --> E[LangGraph workflow]
  E --> F[Gemini intent and extraction]
  E --> G[MySQL repository]
  F --> H[Guest reply]
  G --> I[Booking lead or service request]
  I --> J[Department notification]
```

LangGraph nodes handle conversation logic. Database and HTTP operations are kept outside those nodes.

## Project structure

```
.
├── app/
│   ├── assistant.py       # LangGraph state, nodes and terminal demo
│   ├── config.py          # Environment settings
│   ├── database.py        # MySQL connection factory
│   ├── notifications.py   # Department notification helper
│   ├── repository.py      # Parameterized SQL operations
│   └── whatsapp.py        # WhatsApp Cloud API sender
├── tests/
│   └── test_smoke.py
├── .env.example
├── .gitignore
├── requirements.txt
├── schema.sql
└── webhook.py
```

## Requirements

- Python 3.11+
- MySQL 8.x for persistence features
- Google AI API key for Gemini-powered conversations
- Meta WhatsApp Cloud API test number for WhatsApp integration
- ngrok or another HTTPS tunnel for local webhook testing

## Local setup

1. Clone the project and create a virtual environment:

   ```bash
   git clone https://github.com/bhavindobariya7777/hotel-ai-guest-assistant.git
   cd hotel-ai-guest-assistant
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create your local environment file:

   ```bash
   cp .env.example .env
   ```

   Add your own `GOOGLE_API_KEY`. Never commit `.env`.

3. Start the terminal demo:

   ```bash
   python -m app.assistant
   ```

4. Run tests:

   ```bash
   pytest -q
   ```

5. For MySQL, execute `schema.sql` with an administrator account. Create a least-privilege application DB user and configure the DB variables in `.env`.

6. For local WhatsApp integration, configure the Meta credentials, then run:

   ```bash
   uvicorn webhook:app --reload --port 8000
   ngrok http 8000
   ```

   Set Meta's callback URL to the HTTPS tunnel URL plus `/webhook`. Use the same verification token in Meta and `.env`; the app secret is used to validate POST signatures.

## Demo hotel facts

The fictional Sunrise Hotel data is defined in `app/assistant.py`: check-in 2 PM, checkout 11 AM, breakfast 7–10 AM, pool 8 AM–8 PM, gym 6 AM–10 AM, free WiFi, free parking and 24-hour room service. These facts are examples only.

## Important implementation gaps

1. Connect each sender to a persistent guest and conversation, then restore state from MySQL for every message. The current webhook starts with fresh state for every inbound message.
2. Persist inbound/outbound messages and generated leads/requests before acknowledging the webhook.
3. Add atomic webhook deduplication and a durable inbox/outbox worker with retries.
4. Dispatch and track department notifications, including delivery status and failures.
5. Serialize concurrent messages per conversation and add staff identity checks, authorization and audit logging.
6. Add integration tests for Gemini extraction, repository transactions, HMAC validation, duplicate events and failure paths.
7. Review Meta's current WhatsApp policies, templates, opt-in, privacy, retention and billing before production deployment.

FastAPI `BackgroundTasks` is not a durable queue. An accepted API request does not prove a WhatsApp message was delivered. This repository is a learning/local MVP scaffold, not a production-ready hotel system.

## Security

- Never commit API keys, access tokens, database passwords or real guest data.
- Use parameterized SQL and a least-privilege database account.
- Keep tokens and sensitive guest details out of logs.
- Use HTTPS and validate `X-Hub-Signature-256` against the raw request body.
- Start with Meta test numbers and verified test recipients.
