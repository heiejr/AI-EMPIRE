# LUQÉN

Offline-first foundation for a multi-agent business operating system.

## Implemented in this branch
- SQLite persistence in the user's home directory under .luqen/luqen.db (or LUQEN_DATA_DIR).
- 35 registered agent profiles with department and mission.
- Task creation, assignment, completion and event history.
- Agent-to-agent internal messages.
- Approval queue for protected actions: spending, subscriptions, publishing, external messages, commitments, financial transactions, public deployments, destructive operations and account access.
- Opportunity scoring with explicit cost and risk penalties.
- Local Ollama availability and generation adapter, with real task execution when a model is configured.\n- PySide6 desktop control room with live workforce/task refresh and local-model status check.\n- GitHub Actions test workflow.
- Loopback-first FastAPI service and Windows install/start scripts.

Important: registered agents are role definitions, not 35 concurrently running model instances. Real reasoning requires a local Ollama model or configured provider. The API defaults to 127.0.0.1 and must not be exposed publicly without authentication.

## Windows quick start
1. Install Python 3.10 or newer.
2. Run install.bat.
3. Run start.bat.
4. The desktop control room opens. To use the API instead, run `python -m luqen.cli api` and open http://127.0.0.1:8765/docs.

## CLI
    python -m luqen.cli init
    python -m luqen.cli status
    python -m luqen.cli ollama
    python -m luqen.cli api\n    python -m luqen.cli desktop

## API
- GET /health, /overview, /agents, /tasks
- POST /tasks
- POST /tasks/{id}/complete\n- POST /tasks/{id}/run (executes through configured Ollama model)
- POST /approvals
- POST /approvals/{id}/decision
- POST /opportunities

## Tests
    pip install -e ".[test]"
    pytest

## Safety and limitations
The approval queue records owner decisions; it does not itself perform external actions. External integrations, phone calls, public publishing, payments, and credentials are intentionally not configured. No revenue, customers, or live AI activity are fabricated. Desktop client, 3D headquarters, richer orchestration and integration adapters are subsequent build increments.

## Additional modules now included
- Interactive CSS 3D headquarters at `/hq`, designed to work without a 3D CDN.
- Background queue runtime controls: `POST /runtime/start`, `pause`, `resume`, `stop`, and `GET /runtime`.
- Persistent agent memory and project/task linking.
- ZAR finance ledger separating potential, confirmed and received revenue from confirmed and paid expenses.
- CRM contact records and content draft storage. These are internal records only; no outreach or publishing is performed.
- Revenue model portfolio and launch-readiness checklist.
- Free public research adapters for Hacker News and arXiv. Online calls require internet.
- Optional offline voice: pyttsx3 text-to-speech and Vosk speech recognition. Install with `pip install -e ".[voice]"`, download a Vosk model, and set `LUQEN_VOSK_MODEL` in `.env`.

## Launch modes
- `start.bat`: starts the local API and opens the interactive 3D headquarters at http://127.0.0.1:8765/hq.
- `desktop.bat`: starts the separate PySide6 control-room desktop.
- `backup.bat`: creates a timestamped SQLite backup.
- `stop.bat`: prints process shutdown guidance.

## Important operating boundaries
The queue runner is a single local worker, not 35 simultaneous independent minds. It needs a configured Ollama model; until then it cannot perform reasoning tasks. Research endpoints call public services and need internet. Twilio phone calling is implemented behind an owner approval gate and requires credentials plus a funded Twilio account. Payment processing, publishing, outbound messages, hosting and other account-specific integrations remain unconfigured and approval-gated. The finance ledger is manual bookkeeping, not a bank integration.
