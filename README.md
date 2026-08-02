# 🌙 Lumina — A Production-Grade Hybrid Chatbot

Lumina is a **hybrid chatbot platform**: a fast, deterministic **rule-based engine** layered in front of a **TF-IDF retrieval-based engine**, exposed through a proper REST API, backed by a real database, and packaged for production deployment — REST API, persistence, auth, rate limiting, structured logging, Docker, CI, tests, and a web chat UI included.

```
You: hello
Lumina: Hey there! How can I help you today?          [engine: rule]

You: what is a hybrid chatbot
Lumina: A hybrid chatbot blends rule-based logic for   [engine: retrieval, confidence: 0.71]
predictable, structured replies with retrieval-based
matching for flexible, knowledge-driven answers...
```

---

## ✨ Why "hybrid"?

| Layer | Handles | How |
|---|---|---|
| 🧩 **Rule engine** | Greetings, farewells, thanks, time/date, jokes, commands | Regex intents defined in `data/rules.json` — instant, deterministic, zero false positives |
| 🔎 **Retrieval engine** | Open-ended questions | TF-IDF vectorization + cosine similarity over every question in the knowledge base (`scikit-learn`), with a pure-stdlib `difflib` fallback if `scikit-learn` isn't installed |
| 🤷 **Fallback** | Anything unrecognized | A friendly "I don't know yet" reply, inviting the user (or an admin) to teach Lumina |

The **hybrid orchestrator** (`app/engines/hybrid.py`) tries the rule engine first — cheap and certain — and only falls through to similarity search when nothing matches. This is the same layering pattern used by many production conversational systems: deterministic short-circuits in front of a probabilistic fallback.

---

## 🏗️ Architecture

```
lumina-chatbot/
├── app/
│   ├── main.py              # FastAPI app, lifespan (DB init/seed/index), middleware
│   ├── config.py             # Environment-driven settings (single source of truth)
│   ├── database.py           # SQLAlchemy engine/session + ORM models
│   ├── schemas.py            # Pydantic request/response models
│   ├── logger.py             # Rotating file + console logging
│   ├── security.py           # API-key auth dependency
│   ├── rate_limit.py         # In-memory sliding-window rate limiter
│   ├── seed.py                # First-run knowledge base seeding
│   ├── engine_manager.py     # Shared engine singleton + index refresh
│   ├── engines/
│   │   ├── rules.py           # Rule-based engine
│   │   ├── retrieval.py       # TF-IDF retrieval engine (+ difflib fallback)
│   │   └── hybrid.py          # Orchestrator combining both
│   └── routers/
│       ├── chat.py            # POST /chat, GET/DELETE /chat/history/{id}
│       ├── knowledge.py       # CRUD for the knowledge base
│       └── health.py          # GET /health
├── cli.py                     # Terminal chat client, reuses the same engines
├── data/
│   ├── knowledge_base.json    # Seed Q&A data
│   └── rules.json             # Rule/intent definitions
├── frontend/index.html         # Single-file web chat UI (served at `/`)
├── tests/                     # pytest suite: engines + full API integration
├── docker/                    # Dockerfile + docker-compose.yml
├── .github/workflows/ci.yml   # Test matrix + Docker build on push/PR
├── requirements.txt / requirements-dev.txt
├── .env.example
└── pytest.ini
```

**Data flow:** `main.py` boots → `init_db()` creates tables → `seed_knowledge_base()` loads `data/knowledge_base.json` into the DB on first run only → `refresh_index()` builds the TF-IDF index from the DB. Every knowledge CRUD call re-runs `refresh_index()` so new answers are queryable immediately, with no restart required.

---

## 🚀 Quickstart

**Requirements:** Python 3.10+

```bash
git clone <this-repo>
cd lumina-chatbot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

uvicorn app.main:app --reload
```

Open **http://localhost:8000** for the web chat UI, or **http://localhost:8000/docs** for interactive Swagger API docs.

**Prefer the terminal?**

```bash
python cli.py
```

The CLI shares the exact same engine instances and knowledge base as the API — no duplicated logic.

---

## 🔌 REST API

All endpoints are versioned under `/api/v1`.

### Chat

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/chat` | Send a message, get a reply. Omit `session_id` to start a new session. |
| `GET` | `/api/v1/chat/history/{session_id}` | Retrieve a session's message history |
| `DELETE` | `/api/v1/chat/history/{session_id}` | Delete a session and its history |

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "what is a hybrid chatbot"}'
```
```json
{
  "session_id": "a2674c32-8b01-4152-9b7b-5850f1ba2b6e",
  "reply": "A hybrid chatbot blends rule-based logic ...",
  "engine": "retrieval",
  "confidence": 0.71,
  "timestamp": "2026-08-02T11:23:46Z"
}
```

### Knowledge base

| Method | Path | Auth\* | Description |
|---|---|---|---|
| `GET` | `/api/v1/knowledge` | – | List entries (optional `?category=` filter) |
| `GET` | `/api/v1/knowledge/{id}` | – | Get a single entry |
| `POST` | `/api/v1/knowledge` | ✅ | Create a new Q&A pair |
| `PUT` | `/api/v1/knowledge/{id}` | ✅ | Update an entry |
| `DELETE` | `/api/v1/knowledge/{id}` | ✅ | Delete an entry |

\* Write endpoints require an `X-API-Key` header **only if** `REQUIRE_API_KEY=true` (disabled by default for local dev).

```bash
curl -X POST http://localhost:8000/api/v1/knowledge \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{"question": "What is your favorite color", "answer": "I like all colors of the spectrum!"}'
```

### Health

```
GET /health → { "status": "ok", "version": "1.0.0", "environment": "production", "knowledge_base_size": 42 }
```

---

## ⚙️ Configuration

Every setting lives in `app/config.py` and is sourced from environment variables (see `.env.example`):

| Variable | Default | Description |
|---|---|---|
| `ENV` | `development` | `development` \| `staging` \| `production` |
| `DATABASE_URL` | `sqlite:///./data/lumina.db` | Any SQLAlchemy-compatible URL (Postgres, MySQL, ...) |
| `REQUIRE_API_KEY` | `false` | Enforce `X-API-Key` on knowledge write endpoints |
| `API_KEY` | – | The expected key value when `REQUIRE_API_KEY=true` |
| `RATE_LIMIT_REQUESTS` / `RATE_LIMIT_WINDOW_SECONDS` | `60` / `60` | Per-client sliding-window rate limit |
| `SIMILARITY_THRESHOLD` | `0.35` | Minimum cosine similarity to accept a retrieval match |
| `MAX_HISTORY_MESSAGES` | `50` | Messages returned per history request |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `LOG_LEVEL` | `INFO` | Python logging level |

---

## 🧠 How the engines work

**Rule engine** (`app/engines/rules.py`): loads regex patterns and response templates from `data/rules.json`, tries each pattern in order, and returns the first intent match. Dynamic responses (like `__TIME__`) are resolved at call time. Reloadable at runtime via `RuleEngine.reload()`.

**Retrieval engine** (`app/engines/retrieval.py`): builds a TF-IDF matrix over every knowledge base question with `scikit-learn`, then scores an incoming query against it with cosine similarity. Returns the best match's answer if it clears `SIMILARITY_THRESHOLD`. If `scikit-learn` isn't installed, it transparently falls back to `difflib.SequenceMatcher` so the app still runs with zero extra dependencies (with an adjusted threshold, since difflib scores behave differently).

**Hybrid orchestrator** (`app/engines/hybrid.py`): rule engine → retrieval engine → fallback, first match wins.

---

## 🧪 Testing

```bash
pip install -r requirements-dev.txt
pytest                        # run the full suite
pytest --cov=app --cov-report=term-missing   # with coverage
```

The suite (21 tests) covers:
- **`test_rules.py`** — intent matching, case-insensitivity, dynamic placeholders
- **`test_retrieval.py`** — exact/paraphrase matching, threshold behavior, empty index
- **`test_hybrid_engine.py`** — engine precedence and fallback behavior
- **`test_api.py`** — full HTTP integration: chat sessions, history, knowledge CRUD, validation errors

Tests run against an isolated temporary SQLite database (`tests/conftest.py`) — your real `data/lumina.db` is never touched.

CI (`.github/workflows/ci.yml`) runs the suite across Python 3.10–3.12 and builds the Docker image on every push/PR to `main`.

---

## 🐳 Docker

```bash
cd docker
docker compose up --build
```

This builds the image, runs Lumina on port `8000`, and persists the SQLite database and logs in named volumes (`lumina_data`, `lumina_logs`) so data survives container restarts. The image runs as a non-root user and ships with a `HEALTHCHECK` hitting `/health`.

For production, point `DATABASE_URL` at a managed Postgres instance instead of SQLite — no code changes required, just the connection string.

---

## 🔒 Production hardening checklist

- [ ] Set `ENV=production`, `DEBUG=false`
- [ ] Set `REQUIRE_API_KEY=true` and a strong, secret `API_KEY`
- [ ] Point `DATABASE_URL` at Postgres/MySQL rather than SQLite
- [ ] Restrict `CORS_ORIGINS` to your actual frontend domain(s)
- [ ] Put the service behind a reverse proxy (nginx/Caddy) with TLS
- [ ] Tune `RATE_LIMIT_REQUESTS`/`RATE_LIMIT_WINDOW_SECONDS` for your traffic; swap the in-memory limiter for a Redis-backed one if running multiple instances/workers
- [ ] Ship `logs/lumina.log` to your log aggregator (or log to stdout only, for container platforms)
- [ ] Run `uvicorn` with multiple `--workers` (already set in the Dockerfile) or behind Gunicorn+Uvicorn workers

---

## 🛠️ Extending Lumina

- **New rule/intent:** add a pattern group to `data/rules.json` — no code changes needed.
- **New knowledge:** `POST /api/v1/knowledge`, or bulk-edit `data/knowledge_base.json` and reseed a fresh database.
- **Swap the retrieval backend:** implement a class with the same `.index()` / `.query()` interface as `RetrievalEngine` (e.g. embeddings + a vector DB) and wire it into `engine_manager.py`.
- **Swap the database:** change `DATABASE_URL` — SQLAlchemy handles the rest.
- **Add a new channel:** the hybrid engine is UI-agnostic (`hybrid_engine.respond(text)`); wrap it in a Slack bot, Discord bot, or anything else alongside the existing REST API and CLI.

---

## 📄 License

Free to use, modify, and share for personal, educational, or commercial projects.

---

*Lumina demonstrates a clean separation between deterministic rule logic and probabilistic retrieval search — a practical, inspectable middle ground between rigid decision trees and full LLM-based chat.*
