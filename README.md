# Email Lead Sorter — n8n + Gemini + Google Sheets

An n8n automation that reads new emails, uses AI to sort them, saves every email to a Google Sheet,
and prepares a reply draft for potential clients (leads). A human checks the draft and sends it.

**Problem:** a small business gets many emails: orders, support questions, spam.
New clients wait too long for an answer, and nobody keeps a list of leads.

**Solution:** this workflow does the first step automatically, every 2 hours (the interval is easy to change).

![Workflow](screenshots/workflow.png)

## How it works

```mermaid
flowchart LR
    A[Gmail Trigger<br/>new email] --> L[Load config<br/>config.json]
    L --> B[Prepare email<br/>clean text + prompt]
    B --> C[Gemini API<br/>JSON answer]
    C --> D[Parse AI answer]
    D --> E[Google Sheets<br/>add row]
    E --> F{Is it a lead?}
    F -- yes --> G[Gmail<br/>create reply draft]
```

1. **Gmail Trigger** checks the inbox every 2 hours for new unread emails (up to 10 per check).
2. **Load config / Parse config** read `config/config.json`: model, company, languages, limits.
3. **Prepare email** (Code node) checks the config, takes the sender, subject and text, and builds the prompt.
4. **Gemini** (HTTP Request to Gemini API) returns a strict JSON answer (structured output with a JSON schema):
   category (`lead` / `support` / `spam` / `other`), urgency, one-sentence summary, client name, budget, reply draft.
5. **Parse AI answer** (Code node) reads the JSON. If the AI answer is broken, the row gets category `error` instead of stopping the workflow.
6. **Google Sheets** adds a new row.
7. For leads, a **reply draft** is created in the same Gmail thread, in the client's language.
   The email is **not sent automatically** (human in the loop).

## Configuration

Settings are separated from code and from secrets:

| What | Where | In Git? |
|---|---|---|
| Default settings (example) | `config/config.example.json` | yes |
| Your settings | `config/config.json` | **no** (`.gitignore`) |
| API keys, OAuth tokens | n8n Credentials | **no** |

| Setting | Meaning | Default |
|---|---|---|
| `llm.model` | Gemini model | `gemini-3.5-flash-lite` |
| `llm.temperature` | 0 = strict, 1 = creative | `0.2` |
| `llm.timeout_seconds` | AI request timeout | `30` |
| `email.max_body_chars` | max email length sent to AI | `4000` |
| `company.name`, `business_type`, `reply_signature` | used in the prompt and reply drafts | Bright Pixel |
| `language.summary` | language of the summary column | `English` |
| `language.reply` | reply language, `auto` = same as the email | `auto` |

The easiest way to change settings is the configurator. It asks questions, shows the Gemini models
available for your API key, tests the chosen model and writes `config/config.json`:

```bash
python3 scripts/configure.py
```

n8n reads the config on every run, no restart needed. If a setting is missing, the workflow stops
with a clear "Config error" message. The polling interval and the Gmail search filter are set
in the **Gmail Trigger** node (n8n triggers cannot read files).

## Result

| received_at | from_name | category | urgency | summary | budget |
|---|---|---|---|---|---|
| 2026-12-13T11:02:10Z | Anna Petrova | lead | high | Bakery owner needs a website with a menu and order form by next Friday. | $400 |
| 2026-12-13T11:03:41Z | Tom | support | medium | Client reports the contact form stopped sending messages. | |
| 2026-12-13T11:04:05Z | | spam | low | Advertisement for buying Instagram followers. | |

![Google Sheet](screenshots/sheet.png)
![Reply draft](screenshots/draft.png)

## Tech stack

- n8n (self-hosted, Docker Compose, pinned version)
- Google Gemini API (free tier), structured JSON output
- Gmail API, Google Sheets API (OAuth2)
- JavaScript in n8n Code nodes, Python configurator (standard library only)

## Setup

1. Start n8n: `docker compose up -d` (see `docker-compose.yml`; it mounts `./config` read-only into n8n).
2. Create the config: `python3 scripts/configure.py`.
3. Import `workflow.json` into n8n (Workflows → Import from File).
4. Create credentials: **Gmail OAuth2**, **Google Sheets OAuth2**, **Header Auth** for Gemini
   (name `x-goog-api-key`, value = your Gemini API key).
5. Create a Google Sheet. Paste `sheet-header.tsv` into cell A1:
   `received_at, from_name, from_email, subject, category, urgency, summary, budget, reply_draft, status`
6. In the node **Save to Google Sheets**, choose your sheet.
7. Send a test email (examples in `test-emails.md`) and publish the workflow.

## Roadmap (v0.2)

- [x] Configuration outside the code + configurator
- [ ] Security: system instruction, output validation, data minimization, safe cell format
- [ ] Reliability: message ID as key, no duplicates, error workflow
- [ ] Automated tests, `make verify`, GitHub Actions
- [ ] LLM evaluation set

## Author

Made by Nicole as a portfolio project while learning AI automation.
