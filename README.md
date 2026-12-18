# LUQÉN

An offline-first, local-first multi-agent business operating system.

## Implemented

- 35 registered agent roles across Executive, Research, Product, Revenue, Growth and Operations.
- SQLite persistence for agents, tasks, projects, agent memory, messages, approvals, opportunities, finance, CRM, content drafts and events.
- CEO model-driven project planning that creates 2–8 validated agent tasks and delegates them.
- Single-worker background runtime with start, pause, resume and stop controls.
- Ollama adapter for real local model reasoning; no model activity is faked.
- Interactive CSS 3D headquarters served at `/hq`, with live department states, project planning, runtime controls and an actionable owner approval queue.
- Agent inbox context and automatic completion reports to CEO/COO, plus atomic task claiming to prevent duplicate execution and explicit manual retry for failed work.
- Factual daily operating report combining task status, failures, approvals, projects, opportunities and recorded ZAR ledger entries.
- PySide6 desktop control-room application.
- Business-model portfolio and opportunity scoring.
- Public research adapters for Hacker News and arXiv.
- ZAR ledger separating potential, confirmed and received revenue from confirmed and paid expenses.
- CRM contact records and content draft storage.
- Offline voice helpers: local TTS and Vosk speech recognition.
- Optional Twilio calling with an explicit approval gate.
- Windows install, start, desktop, backup and stop scripts.
- Initial pytest suite and GitHub Actions matrix for Windows/Linux and Python 3.10/3.11.

## Windows setup

1. Install Python 3.10 or newer.
2. Run `install.bat`. It creates a virtual environment, installs the desktop and test dependencies, and copies `.env.example` to `.env`.
3. Install Ollama, download a model, then set `LUQEN_OLLAMA_MODEL` in `.env` to the exact name shown by `ollama list`.
4. Run `start.bat` to launch the local API and open the 3D headquarters.
5. Use the HQ's **CREATE PROJECT + PLAN TASKS** action to ask the CEO model to break an objective into agent tasks.
6. Press **START AGENTS** to run the queue. This requires Ollama to be running and the configured model to exist.

To open the separate desktop control room, run `desktop.bat`.

## Local AI

Default Ollama URL: `http://127.0.0.1:11434`.

Example commands:

```cmd
ollama list
ollama pull llama3.2
```

Then set `LUQEN_OLLAMA_MODEL=llama3.2:latest` (or the exact name shown by your Ollama installation) in `.env`.

The 35 entries are specialized agent roles, not 35 separate model instances. The first runtime uses one local model worker to execute queued tasks. Without a configured model, planning and task execution are unavailable.

## Voice and phone calls

Offline speech recognition is optional. Install `pip install -e ".[voice]"`, download a Vosk model, and set `LUQEN_VOSK_MODEL` to its directory. Local speech output uses pyttsx3.

Twilio calling is optional and may incur charges. Configure `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `TWILIO_FROM_NUMBER` in `.env`. A call request is stored as a pending approval. The owner must approve it, then explicitly press **PLACE APPROVED CALL**. No calls are placed automatically.

## Useful API routes

- `GET /health`, `/overview`, `/report/daily`, `/agents`, `/tasks`, `/events`, `/messages`
- `POST /tasks`, `POST /tasks/{id}/run`, `POST /tasks/{id}/complete`, `POST /tasks/{id}/retry` (explicit retry of failed work)
- `GET /runtime`; `POST /runtime/start`, `pause`, `resume`, `stop`
- `GET /projects`; `POST /projects`; `POST /projects/{id}/plan`
- `GET /memory`; `POST /memory`
- `GET /approvals`; `POST /approvals`; `POST /approvals/{id}/decision`
- `GET /opportunities`; `POST /opportunities`
- `GET /finance`; `POST /finance`
- `GET /crm/contacts`; `POST /crm/contacts`
- `GET /content/drafts`; `POST /content/drafts`
- `GET /research/hackernews?q=...`; `GET /research/arxiv?q=...`
- `POST /voice/speak`; `POST /voice/listen`
- `POST /voice/calls/request`; `POST /voice/calls/{approval_id}/execute`
- `GET /hq`

API documentation is at http://127.0.0.1:8765/docs while the local server is running.

## Tests

```cmd
pip install -e ".[test]"
pytest -q
```

GitHub Actions is configured to test on Windows and Linux with Python 3.10 and 3.11. A prior run failed because the initial TOML metadata was malformed; that metadata has since been corrected. The corrected revision still needs a fresh successful run before the build can be called verified.

## Safety, privacy and limitations

- The local API binds to loopback by default. Do not expose it publicly without authentication and security review.
- Spending, subscriptions, publishing, outbound messages, commitments, account access, deployments, destructive actions and phone calls require owner approval.
- The approval queue records the decision. Only the Twilio call adapter currently performs an external action after approval.
- Finance is a manual ledger, not a bank/payment integration. It does not invent customers, sales or revenue.
- CRM and content features store internal records and drafts; they do not contact customers or publish content.
- Public research endpoints require internet access and should be used within source terms and rate limits.
- Telephony requires working credentials, a configured caller ID and a funded provider account.
- The app, database and local records work offline; internet research and external services do not.
- This is an actively developing first release, not a finished commercial platform. Windows installation and end-to-end behavior still need to be exercised on the owner's machine.
