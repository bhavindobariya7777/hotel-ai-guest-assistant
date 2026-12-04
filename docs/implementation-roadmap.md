# Implementation Roadmap

## Phase 1 — Local conversation workflow
- [x] LangGraph state and intent routing.
- [x] FAQ node grounded in demo facts.
- [x] Booking enquiry and guest service request extraction.
- [x] Draft cancellation.
- [ ] Expand tests for structured Gemini extraction and invalid inputs.

## Phase 2 — Database persistence
- [x] MySQL schema for guests, conversations, messages, leads, departments, requests and notifications.
- [x] Basic parameterized repository operations.
- [ ] Integrate persistence into the inbound message lifecycle.
- [ ] Serialize concurrent messages and enforce one active conversation per guest.
- [ ] Persist generated leads and requests transactionally with message processing.

## Phase 3 — WhatsApp integration
- [x] Cloud API text sender.
- [x] GET webhook verification and POST HMAC signature validation.
- [ ] Persist inbound event before acknowledging Meta.
- [ ] Deduplicate webhook message IDs.
- [ ] Restore conversation state for each sender.
- [ ] Durable worker/outbox, retry policy and delivery-status updates.
- [ ] Integrate staff notifications and failure tracking.

## Phase 4 — Production readiness
- [ ] Confirm hotel-approved FAQs, department mappings and escalation contacts.
- [ ] Review consent, privacy, retention and access controls.
- [ ] Configure durable hosting, HTTPS, monitoring, backups and secret management.
- [ ] Complete Meta business, phone number, templates and policy checks.
- [ ] Run end-to-end acceptance tests with authorized test recipients.

Do not mark a phase complete merely because its schema or helper function exists. Verify the integrated behavior and tests first.
