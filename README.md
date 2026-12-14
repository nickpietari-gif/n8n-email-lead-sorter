# Email Lead Sorter — n8n + Gemini + Google Sheets

An n8n automation that reads new emails, uses AI to sort them, saves every email to a Google Sheet,
and prepares a reply draft for potential clients (leads). A human checks the draft and sends it.

**Problem:** a small business gets many emails: orders, support questions, spam.
New clients wait too long for an answer, and nobody keeps a list of leads.

**Solution:** this workflow does the first step automatically, every 2 hours (the check interval is easy to change).

![Workflow](screenshots/workflow.png)

## How it works

```mermaid
flowchart LR
    A[Gmail Trigger<br/>new email] --> B[Prepare email<br/>clean text + prompt]
    B --> C[Gemini API<br/>JSON answer]
    C --> D[Parse AI answer]
    D --> E[Google Sheets<br/>add row]
    E --> F{Is it a lead?}
    F -- yes --> G[Gmail<br/>create reply draft]
```

1. **Gmail Trigger** checks the inbox every 2 hours for new unread emails (up to 10 per check).
2. **Prepare email** (Code node) takes the sender, subject and text, and builds the prompt.
3. **Gemini** (HTTP Request to Gemini API) returns a strict JSON answer (structured output with a JSON schema):
   category (`lead` / `support` / `spam` / `other`), urgency, one-sentence summary, client name, budget, reply draft.
4. **Parse AI answer** (Code node) checks the JSON. If the AI answer is broken, the row gets category `error` instead of stopping the workflow.
5. **Google Sheets** adds a new row.
6. For leads, a **reply draft** is created in the same Gmail thread, in the client's language.
   The email is **not sent automatically** (human in the loop).

## Result

| received_at | from_name | category | urgency | summary | budget |
|---|---|---|---|---|---|
| 2026-12-13T11:02:10Z | Anna Petrova | lead | high | Bakery owner needs a website with a menu and order form by next Friday. | $400 |
| 2026-12-13T11:03:41Z | Tom | support | medium | Client reports the contact form stopped sending messages. | |
| 2026-12-13T11:04:05Z | | spam | low | Advertisement for buying Instagram followers. | |

![Google Sheet](screenshots/sheet.png)
![Reply draft](screenshots/draft.png)

## Tech stack

- n8n (self-hosted in Docker)
- Google Gemini API (free tier), structured JSON output
- Gmail API, Google Sheets API (OAuth2)
- JavaScript in n8n Code nodes

## Setup

1. Import `workflow.json` into n8n (Workflows → Import from File).
2. Create credentials: **Gmail OAuth2**, **Google Sheets OAuth2**, **Header Auth** for Gemini
   (name `x-goog-api-key`, value = your Gemini API key).
3. Create a Google Sheet. Put these column names in row 1:
   `received_at, from_name, from_email, subject, category, urgency, summary, budget, reply_draft, status`
4. In the node **Save to Google Sheets**, choose your sheet.
5. Send a test email (examples in `test-emails.md`) and activate the workflow.

## Ideas for next version

- Send a Telegram / Slack notification for urgent leads.
- Add a "status" dropdown in the sheet (new → answered → won / lost).
- Use WhatsApp or a website form as another input.
- Error workflow that reports failed runs.

## Author

Made by Nicole as a portfolio project while learning AI automation.
