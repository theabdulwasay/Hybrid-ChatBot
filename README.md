<h1 align="center">🌙 Lumina</h1>

<p align="center">
<b>Production-Grade Hybrid AI Chatbot Platform</b>
</p>

<p align="center">
Rule Engine • Retrieval Engine • REST API • Docker • FastAPI • SQLAlchemy
</p>

<p align="center">
<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=2500&pause=1000&color=F0C987&center=true&vCenter=true&width=800&lines=Production-Grade+Hybrid+Chatbot;Rule-Based+%2B+TF-IDF+Retrieval;FastAPI+%7C+Docker+%7C+REST+API;Built+for+Real-World+Deployment" alt="typing-svg" />
</p>

<p align="center">
<img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/FastAPI-Latest-009688?logo=fastapi&logoColor=white" />
<img src="https://img.shields.io/badge/SQLAlchemy-ORM-D71F00?logo=sqlite&logoColor=white" />
<img src="https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white" />
<img src="https://img.shields.io/badge/Tests-21%20passing-brightgreen?logo=pytest&logoColor=white" />
<img src="https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white" />
<img src="https://img.shields.io/badge/API-REST-FF6B6B" />
<img src="https://img.shields.io/badge/License-MIT-success" />
</p>

<pre align="center">
██╗     ██╗   ██╗███╗   ███╗██╗███╗   ██╗ █████╗ 
██║     ██║   ██║████╗ ████║██║████╗  ██║██╔══██╗
██║     ██║   ██║██╔████╔██║██║██╔██╗ ██║███████║
██║     ██║   ██║██║╚██╔╝██║██║██║╚██╗██║██╔══██║
███████╗╚██████╔╝██║ ╚═╝ ██║██║██║ ╚████║██║  ██║
╚══════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝
</pre>

<p align="center"><i>A rule engine and a retrieval engine, in conversation with each other — and with you.</i></p>

---

## 🎬 See it in action

```
You: hello
Lumina: Hey there! How can I help you today?              [engine: rule]

You: what is a hybrid chatbot
Lumina: A hybrid chatbot blends rule-based logic for      [engine: retrieval · confidence: 0.71]
        predictable, structured replies with retrieval-
        based matching for flexible, knowledge-driven
        answers, giving you both reliability and
        flexibility.

You: what is the meaning of life
Lumina: I'm not sure I understand yet. Could you           [engine: fallback]
        rephrase that, or teach me via the /knowledge API?
```

> 💡 Drop a `demo.gif` into `assets/` and swap in `<img src="assets/demo.gif" width="900">` here to show off the live web UI.

---

## 🌈 Feature Highlights

<table align="center">
<tr>
<td align="center" width="160">⚡<br><b>Rule Engine</b><br><sub>Instant regex intents</sub></td>
<td align="center" width="160">🧠<br><b>TF-IDF Retrieval</b><br><sub>Cosine similarity search</sub></td>
<td align="center" width="160">💾<br><b>Real Persistence</b><br><sub>SQLAlchemy + SQLite/Postgres</sub></td>
<td align="center" width="160">🔒<br><b>API Auth</b><br><sub>X-API-Key on writes</sub></td>
</tr>
<tr>
<td align="center" width="160">🚦<br><b>Rate Limiting</b><br><sub>Sliding-window middleware</sub></td>
<td align="center" width="160">📊<br><b>Structured Logging</b><br><sub>Rotating file + console</sub></td>
<td align="center" width="160">🐳<br><b>Docker Ready</b><br><sub>Non-root, healthcheck built-in</sub></td>
<td align="center" width="160">🧪<br><b>21 Tests Passing</b><br><sub>Engines + full API</sub></td>
</tr>
<tr>
<td align="center" width="160">🚀<br><b>CI/CD</b><br><sub>GitHub Actions matrix</sub></td>
<td align="center" width="160">🌐<br><b>REST API</b><br><sub>Versioned, OpenAPI docs</sub></td>
<td align="center" width="160">💬<br><b>Web Chat UI</b><br><sub>Single-file, no build step</sub></td>
<td align="center" width="160">⌨<br><b>CLI Client</b><br><sub>Shares the same engines</sub></td>
</tr>
</table>

---

## 🏗️ Architecture

```
        👤 User
          │
          ▼
     🌐 REST API  (FastAPI · versioned under /api/v1)
          │
          ▼
   🔀 Hybrid Engine  (app/engines/hybrid.py)
          │
   ┌──────┴──────┐
   ▼             ▼
🧩 Rule Engine   🔎 Retrieval Engine
(regex intents)  (TF-IDF + cosine similarity)
   │             │
   └──────┬──────┘
          ▼
  💾 Knowledge Base  (SQLAlchemy → SQLite/Postgres)
```

### Request flow

```
 👤 message
    │
    ▼
 🧩 Rule Engine ──── match? ──── Yes ──▶ 💬 Reply (instant, confidence 1.0)
    │
    No
    │
    ▼
 🔎 Retrieval Engine ── score ≥ threshold? ── Yes ──▶ 💬 Best-matching answer
    │
    No
    │
    ▼
 🤷 Fallback ──▶ 💬 "I don't know yet — teach me?"
```

Rule engine first (cheap, deterministic) → retrieval engine second (probabilistic similarity search) → fallback last. First match wins.

---

## 📂 Project Structure

```
📦 lumina-chatbot
 ┣ 📂 app
 ┃ ┣ 📜 main.py            FastAPI app · lifespan · middleware
 ┃ ┣ 📜 config.py           Environment-driven settings
 ┃ ┣ 📜 database.py         SQLAlchemy engine/session + ORM models
 ┃ ┣ 📜 schemas.py          Pydantic request/response models
 ┃ ┣ 📜 logger.py           Rotating file + console logging
 ┃ ┣ 🔒 security.py         API-key auth dependency
 ┃ ┣ 🚦 rate_limit.py       Sliding-window rate limiter
 ┃ ┣ 📜 seed.py             First-run knowledge base seeding
 ┃ ┣ 📜 engine_manager.py   Shared engine singleton + index refresh
 ┃ ┣ 🧠 engines
 ┃ ┃ ┣ rules.py             Rule-based engine
 ┃ ┃ ┣ retrieval.py         TF-IDF retrieval engine (+ difflib fallback)
 ┃ ┃ ┗ hybrid.py            Orchestrator combining both
 ┃ ┗ 🌐 routers
 ┃   ┣ chat.py              POST /chat · GET/DELETE /chat/history/{id}
 ┃   ┣ knowledge.py         CRUD for the knowledge base
 ┃   ┗ health.py            GET /health
 ┣ ⌨ cli.py                 Terminal chat client — reuses the same engines
 ┣ 📂 data
 ┃ ┣ knowledge_base.json    Seed Q&A data
 ┃ ┗ rules.json             Rule/intent definitions
 ┣ 💻 frontend/index.html   Single-file web chat UI (served at "/")
 ┣ 🧪 tests                 pytest suite — engines + full API integration
 ┣ 🐳 docker                Dockerfile + docker-compose.yml
 ┣ ⚙ .github/workflows      CI: test matrix + Docker build
 ┣ requirements.txt / requirements-dev.txt
 ┣ .env.example
 ┗ 📜 README.md
```

---

## 🚀 Installation

```
 1. Clone the repo
        ↓
 2. Create a virtual environment
        ↓
 3. Install dependencies
        ↓
 4. Configure .env
        ↓
 5. Run FastAPI
        ↓
 6. Open your browser 🎉
```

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

The CLI shares the exact same engine instances and knowledge base as the API — zero duplicated logic.

---

## 💻 API Showcase

<table>
<tr><th>💬 Send a message</th></tr>
<tr><td>

```bash
POST /api/v1/chat
Content-Type: application/json

{ "message": "what is a hybrid chatbot" }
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

</td></tr>
</table>

<table>
<tr><th>🧠 Teach it something new</th></tr>
<tr><td>

```bash
POST /api/v1/knowledge
X-API-Key: your-secret-key
Content-Type: application/json

{
  "question": "What is your favorite color",
  "answer": "I like all colors of the spectrum!"
}
```

```json
{
  "id": 16,
  "question": "What is your favorite color",
  "answer": "I like all colors of the spectrum!",
  "category": "general",
  "created_at": "2026-08-02T11:23:46Z",
  "updated_at": "2026-08-02T11:23:46Z"
}
```

</td></tr>
</table>

### Full endpoint reference

| Method | Path | Auth\* | Description |
|---|---|---|---|
| `POST` | `/api/v1/chat` | – | Send a message, get a reply |
| `GET` | `/api/v1/chat/history/{session_id}` | – | Retrieve session history |
| `DELETE` | `/api/v1/chat/history/{session_id}` | – | Delete a session |
| `GET` | `/api/v1/knowledge` | – | List knowledge entries |
| `GET` | `/api/v1/knowledge/{id}` | – | Get a single entry |
| `POST` | `/api/v1/knowledge` | ✅ | Create a new Q&A pair |
| `PUT` | `/api/v1/knowledge/{id}` | ✅ | Update an entry |
| `DELETE` | `/api/v1/knowledge/{id}` | ✅ | Delete an entry |
| `GET` | `/health` | – | Health check |

\* Write endpoints require an `X-API-Key` header **only if** `REQUIRE_API_KEY=true` (disabled by default for local dev).

---

## 🧠 How the Hybrid Engine Works

| Layer | Handles | How |
|---|---|---|
| 🧩 **Rule engine** | Greetings, farewells, thanks, time/date, jokes, commands | Regex intents defined in `data/rules.json` — instant, deterministic, zero false positives |
| 🔎 **Retrieval engine** | Open-ended questions | TF-IDF vectorization + cosine similarity over every knowledge base question (`scikit-learn`), with a pure-stdlib `difflib` fallback if `scikit-learn` isn't installed |
| 🤷 **Fallback** | Anything unrecognized | A friendly "I don't know yet" reply, inviting you to teach Lumina via the API |

**Data flow:** `main.py` boots → `init_db()` creates tables → `seed_knowledge_base()` loads `data/knowledge_base.json` into the DB on first run only → `refresh_index()` builds the TF-IDF index from the DB. Every knowledge CRUD call re-runs `refresh_index()`, so new answers are queryable immediately — no restart required.

---

## ⚙️ Configuration

All settings live in `app/config.py`, sourced from environment variables (`.env.example` has the full template):

| Variable | Default | Description |
|---|---|---|
| `ENV` | `development` | `development` \| `staging` \| `production` |
| `DATABASE_URL` | `sqlite:///./data/lumina.db` | Any SQLAlchemy-compatible URL (Postgres, MySQL, ...) |
| `REQUIRE_API_KEY` | `false` | Enforce `X-API-Key` on knowledge write endpoints |
| `API_KEY` | – | Expected key value when `REQUIRE_API_KEY=true` |
| `RATE_LIMIT_REQUESTS` / `RATE_LIMIT_WINDOW_SECONDS` | `60` / `60` | Per-client sliding-window rate limit |
| `SIMILARITY_THRESHOLD` | `0.35` | Minimum cosine similarity to accept a retrieval match |
| `MAX_HISTORY_MESSAGES` | `50` | Messages returned per history request |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `LOG_LEVEL` | `INFO` | Python logging level |

---

## 🧪 Testing

```bash
pip install -r requirements-dev.txt
pytest                                        # run the full suite
pytest --cov=app --cov-report=term-missing    # with coverage
```

<p align="center">
<img src="https://img.shields.io/badge/test_rules.py-5%20passed-brightgreen" />
<img src="https://img.shields.io/badge/test_retrieval.py-4%20passed-brightgreen" />
<img src="https://img.shields.io/badge/test_hybrid__engine.py-3%20passed-brightgreen" />
<img src="https://img.shields.io/badge/test_api.py-9%20passed-brightgreen" />
</p>

Tests run against an isolated temporary SQLite database (`tests/conftest.py`) — your real `data/lumina.db` is never touched. CI (`.github/workflows/ci.yml`) runs the suite across Python 3.10–3.12 and builds the Docker image on every push/PR to `main`.

---

## 🐳 Docker

```bash
cd docker
docker compose up --build
```

Builds the image, runs Lumina on port `8000`, and persists the SQLite database and logs in named volumes (`lumina_data`, `lumina_logs`) so data survives container restarts. The image runs as a **non-root user** and ships with a `HEALTHCHECK` hitting `/health`.

For production, point `DATABASE_URL` at a managed Postgres instance instead of SQLite — no code changes required, just the connection string.

---

## 🔒 Production Hardening Checklist

- [ ] Set `ENV=production`, `DEBUG=false`
- [ ] Set `REQUIRE_API_KEY=true` and a strong, secret `API_KEY`
- [ ] Point `DATABASE_URL` at Postgres/MySQL rather than SQLite
- [ ] Restrict `CORS_ORIGINS` to your actual frontend domain(s)
- [ ] Put the service behind a reverse proxy (nginx/Caddy) with TLS
- [ ] Tune rate-limit env vars for your traffic; swap the in-memory limiter for a Redis-backed one across multiple instances/workers
- [ ] Ship `logs/lumina.log` to your log aggregator (or log to stdout only, for container platforms)
- [ ] Run `uvicorn` with multiple `--workers` (already set in the Dockerfile) or behind Gunicorn+Uvicorn workers

---

## 🛠️ Extending Lumina

- **New rule/intent** → add a pattern group to `data/rules.json`, no code changes needed
- **New knowledge** → `POST /api/v1/knowledge`, or bulk-edit `data/knowledge_base.json` and reseed
- **Swap the retrieval backend** → implement `.index()` / `.query()` matching `RetrievalEngine`'s interface (e.g. embeddings + a vector DB) and wire it into `engine_manager.py`
- **Swap the database** → change `DATABASE_URL`, SQLAlchemy handles the rest
- **Add a new channel** → the hybrid engine is UI-agnostic (`hybrid_engine.respond(text)`); wrap it in Slack, Discord, or anything else alongside the existing REST API and CLI

---

## 📄 License

Free to use, modify, and share for personal, educational, or commercial projects — MIT.

---

<p align="center">
⭐ If Lumina was useful to you, consider leaving a star and sharing it.
<br>
Built with 🐍 Python, ⚡ FastAPI, and a healthy respect for boring, reliable engineering.
</p>
<img width="1915" height="854" alt="image" src="https://github.com/user-attachments/assets/7ac7a8c1-9b56-4ff5-bbee-2cb6b896273c" />
<img width="747" height="862" alt="image" src="https://github.com/user-attachments/assets/8bd65457-9ab5-4026-a9dc-0bcb72923211" />
