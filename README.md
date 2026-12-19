# n8n Automation Workflows

Three importable [n8n](https://n8n.io) workflow exports for the automations small businesses actually ask for: lead capture, content scheduling with a human approval step, and order-to-invoice. Each workflow is a valid n8n export (nodes / connections / settings), ships with placeholder credentials only, and is checked by a validator script in this repo.

**Honesty note:** these are demo/template workflows built and validated locally (JSON structure, connection integrity, no-secrets scan). They have not run against a live client's accounts. Endpoints marked `YOUR_*` are placeholders you replace with your own services and credentials. No real keys or tokens are in this repo — the validator fails if secret-shaped values appear.

## The workflows

### 01 — Lead capture → CRM sheet + notification (`workflows/01-lead-capture-crm.json`)
`Webhook → Normalise lead (Set) → Valid email? (IF) → Append to Google Sheets → WhatsApp notify owner` · invalid branch → `Reject invalid lead`

- Normalises name/email/phone/source and stamps `captured_at`.
- The IF gate keeps junk out of the CRM sheet.
- WhatsApp step is a Meta Cloud API HTTP call with `YOUR_PHONE_NUMBER_ID` / `YOUR_WHATSAPP_TOKEN` placeholders — swap for email/Slack/Telegram if preferred.
- **SMB mapping:** website/Instagram lead form → sheet the owner already checks → instant phone ping. This is the Sahavia "never lose a lead" pattern.

### 02 — RSS content scheduler with human approval (`workflows/02-rss-scheduler-approval.json`)
`Schedule (daily 09:00) → RSS Read → Limit 3 → Draft post → Email approver → Wait (webhook) → Approved? → Publish (placeholder API)` · not approved → `Log skipped`

- Human-in-the-loop by design: nothing publishes until the approver resumes the Wait node with `?approved=yes`.
- Publish step is a generic HTTP POST — point it at your scheduler/social API.
- **SMB mapping:** a café/store gets draft posts from its own feed/blog, owner approves from their phone, only then does anything go out.

### 03 — Order form → invoice PDF → email (`workflows/03-order-invoice-pdf.json`)
`Webhook → Calculate invoice (Code) → Build invoice HTML → HTML→PDF (placeholder service) → Email invoice`

- The Code node computes subtotal, tax (default 18%, overridable per order) and total from the items array — plain JavaScript, easy to audit.
- PDF conversion is an HTTP call to `YOUR_PDF_SERVICE`; swap in any HTML-to-PDF API or a self-hosted converter.
- **SMB mapping:** order form on the store site → invoice in the customer's inbox without manual billing.

## Import instructions

1. In n8n: **Workflows → Import from File** → pick a JSON from `workflows/`.
2. Replace every `YOUR_*` placeholder (sheet ID, emails, endpoints, tokens) and attach your own credentials where nodes ask (Google Sheets OAuth2, SMTP).
3. Test with the webhook **Test URL** / "Execute workflow" before activating. Workflows import inactive (`active: false`) on purpose.

## Validate

```bash
python3 scripts/validate_workflows.py
```

Checks: JSON parses, node ids/names unique, every connection source/target is a real node, a trigger exists, node types are standard `n8n-nodes-base.*`, and no secret-shaped strings (only `YOUR_*` placeholders). Real run (19 Dec 2026): **3/3 PASS, 0 errors** — 20 nodes, 17 edges total. A deliberately broken copy (ghost connection) correctly fails.

## Credentials needed (yours, never committed)

| Workflow | Credential | Placeholder |
|---|---|---|
| 01 | Google Sheets OAuth2 | `YOUR_CREDENTIAL_ID`, `YOUR_GOOGLE_SHEET_ID` |
| 01 | WhatsApp Cloud API | `YOUR_PHONE_NUMBER_ID`, `YOUR_WHATSAPP_TOKEN`, `YOUR_OWNER_PHONE` |
| 02 | SMTP | `YOUR_CREDENTIAL_ID`, `YOUR_FROM_EMAIL`, `YOUR_APPROVER_EMAIL` |
| 02 | Social/scheduler API | `YOUR_SOCIAL_API_ENDPOINT`, `YOUR_API_TOKEN` |
| 03 | SMTP + PDF service | `YOUR_FROM_EMAIL`, `YOUR_PDF_SERVICE`, `YOUR_PDF_API_KEY` |

## Scope limits

Templates, not a deployed client system: no live executions, no error-workflow alerting, no deduplication store. Production hardening (idempotency keys on webhooks, retry policies, dead-letter handling) is documented as next steps, not claimed as done.

MIT licensed. Built by Suryansh Thakur (Delhi, India) as a public proof artefact for workflow-automation skills (n8n).
