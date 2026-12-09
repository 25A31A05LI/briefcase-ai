# ⚖️ BriefCase AI

**Multi-Agent Criminal Case File Intelligence**

> Built for the AI & Automation Hackathon — Agentic Workflows track.

---

## 🎯 The Problem

A single Indian criminal case file is **500+ pages** — FIR, charge sheet, 10-30 witness statements, medical reports, case diaries. A defense lawyer must **read the entire bundle** to build a timeline, spot contradictions, and prepare strategy.

India has **~5 crore pending cases**, and **7 of every 10 prisoners are undertrials** — waiting years for trial. Part of the delay isn't the courts; it's the reading.

A contradiction buried on page 417 — "Witness 1 said red shirt, Witness 2 said black" — wins cross-examinations. Humans miss it when fatigued. Machines don't.

---

## 💡 The Solution

**BriefCase AI** is a multi-agent system where **5 specialized AI agents** work like a real legal team:

| Agent | Role | Output |
|-------|------|--------|
| 📥 **Clerk** | Reads & classifies every document | Structured JSON with quoted facts |
| 🕐 **Timeline Builder** | Reconstructs chronological events | Date/time sorted timeline |
| ⚔️ **Contradiction Detective** | Cross-examines documents against each other | Conflicts with both quotes + severity |
| ⚖️ **Legal Analyst** | Explains charges in plain language | Legal analysis (BNS/BNSS sections) |
| 📋 **Brief Writer** | Compiles everything | Complete case brief |

**The killer feature:** Every insight is **cited** — `[Source: Witness Statement 2, Page 3]` with the exact quote. A lawyer verifies in 10 seconds instead of re-reading 10 hours.

---

## 🎬 Demo Modes

### 🎬 Offline Demo Mode (recommended for evaluation)
Uses a cached analysis — **zero API calls**, needs no internet.
1. Start server: `uvicorn app.main:app --reload`
2. Open: `http://127.0.0.1:8000/ui`
3. Click **"🎬 Demo Mode"**

**Why this exists:** Live AI systems are subject to rate limits and network failures. Demo Mode is a **production-grade reliability feature**, not a shortcut — it proves the system's output without depending on cloud infrastructure.

### 🔴 Live Mode
Upload 5 PDFs → full 5-agent pipeline runs in real-time (~90-170s).
Requires: valid `GEMINI_API_KEY` + internet.

---

## 🏗️ Architecture
┌──────────────────────────────────────────────────────────┐
│ Frontend: Pixi.js cinematic 2D law office UI │
│ (WebSocket-driven, animated agents, camera direction) │
└────────────────────────┬─────────────────────────────────┘
│ WebSocket /ws/analyze
┌────────────────────────▼─────────────────────────────────┐
│ Backend: FastAPI + WebSocket orchestration │
│ ┌──────────────────────────────────────────────────┐ │
│ │ Pipeline Orchestrator │ │
│ │ ┌───────┐ ┌──────┐ ┌─────────┐ ┌──────┐ ┌────┐ │ │
│ │ │ Clerk │→│Time- │→│ Contra- │→│Legal │→│Brief│ │ │
│ │ │ (5×) │ │line │ │ diction │ │Analyst│ │ │ │ │
│ │ └───────┘ └──────┘ └─────────┘ └──────┘ └────┘ │ │
│ │ Parallel where possible · Status streamed live │ │
│ └──────────────────────────────────────────────────┘ │
│ ┌──────────────┐ ┌──────────────┐ ┌───────────────┐ │
│ │ Gemini 2.x │ │ Neon Postgres│ │ Demo Cache │ │
│ │ (LLM engine) │ │ (persistence)│ │ (offline) │ │
│ └──────────────┘ └──────────────┘ └───────────────┘ │
└──────────────────────────────────────────────────────────┘

Full design: see [ARCHITECTURE.md](./ARCHITECTURE.md) and [SCHEMA.md](./SCHEMA.md).

---

## 🛠️ Tech Stack

| Layer | Choice | Why |
|-------|--------|-----|
| Language | Python 3.12 | Team proficiency + ecosystem |
| API | FastAPI + Uvicorn | Async-native, auto `/docs`, WebSocket support |
| LLM | Google Gemini (Flash) | 1M context — entire case fits in one prompt |
| Database | Neon Postgres (SQLAlchemy async) | Serverless, JSONB for structured agent output |
| Frontend | Pixi.js + vanilla JS | Cinematic 2D, zero build tools |
| Backup UI | Streamlit | Fail-safe demo path |
| Testing | Pytest + httpx | 10 passing tests on json_utils, live DB, live API |

**Explicitly NOT used:** LangChain, CrewAI, vector databases, OCR libraries, Docker — each adds failure surface. **5 prompts + 5 functions IS the architecture.**

---

## 📁 Project Structure
briefcase-ai/
├── app/
│ ├── main.py # FastAPI app, static mount, lifespan
│ ├── config.py # Settings (Gemini, DB)
│ ├── api/routes.py # REST + WebSocket
│ ├── agents/ # 5 specialist agents (BaseAgent shared logic)
│ ├── orchestrator/ # Pipeline: parallel where possible, DB saves, cache
│ ├── db/ # SQLAlchemy models + case_repository
│ ├── schemas/ # Pydantic API contracts
│ └── services/ # file_service (Gemini uploads), cache_service
├── frontend/ # Pixi.js cinematic UI
│ ├── index.html
│ └── office.js
├── tests/ # 10+ tests, pytest
├── demo_data/ # 5 synthetic demo PDFs
├── make_demo_cache.py # Populate offline cache from DB
└── demo_cache.json # Offline playback data

---

## 🚀 Quick Start

```bash
# 1. Install
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env:
#   GEMINI_API_KEY=...   (from aistudio.google.com — free)
#   DATABASE_URL=postgresql+asyncpg://...  (from neon.tech — free)

# 3. Run backend
uvicorn app.main:app --reload

# 4. Open
# http://127.0.0.1:8000/ui     ← cinematic UI
# http://127.0.0.1:8000/docs   ← REST API

🔌 API Endpoints
Method	Path	Purpose
GET	/	Service info
GET	/docs	Interactive API docs
WS	/ws/analyze	Live agent status streaming
GET	/analyze/{id}	Full analysis result
GET	/analyze/{id}/contradictions	Partial result (queryable during run)
GET	/cases	Historical case list
GET	/demo-cache	Offline playback data
GET	/ui	Cinematic frontend
🛡️ Reliability Features
Multi-model fallback chain — if gemini-3.5-flash is overloaded, the client hops to 3.5-flash-lite, then a third model
Exponential backoff — retries with 2s/4s/8s delays
Demo Mode — offline cached playback, zero API dependency
Graceful DB degradation — if Neon is unreachable, analysis still runs; caching is skipped with a warning
Token-based cancellation — reset button kills all in-flight animations and backend runs permanently
⚖️ Ethical Design
Not legal advice — AI-generated information only; every output ends with disclaimer
Human-in-the-loop — the lawyer makes every decision; we compress reading from weeks to minutes
Synthetic demo data — no real victim/witness data used (which would be legally protected in India)
Every insight cited — verifiable against source documents

👥 Team

1. Y H D RAMAKRISHNA
2. G S D S S KOUSHIK
3. P RAM KIRAN

📜 License



---

## 📄 DELIVERABLE 2: `ARCHITECTURE.md` — Paste-Ready

Create at project root:

```markdown
# BriefCase AI — System Architecture

Deep-dive reference for judges, engineers, and future contributors.

---

## 🎯 Design Principles

1. **Verifiability over fluency** — every AI claim cites source + quote
2. **Reliability over raw speed** — fallback chains, retries, offline mode
3. **Decomposition over monolith** — 5 specialists, each doing one thing
4. **Human-in-the-loop** — AI compresses reading; lawyer makes decisions
5. **Zero-lock-in** — no LangChain/CrewAI; the systems are the code

---

## 🏗️ System Diagram

```mermaid
flowchart TB
    User[👨‍⚖️ Lawyer] -->|Uploads PDFs| UI[Pixi.js Cinematic UI]
    UI <-->|WebSocket live status| API[FastAPI Backend]
    
    API --> Orch[Pipeline Orchestrator]
    
    Orch -->|1. Parallel per doc| Clerk[📥 Clerk Agent ×5]
    Orch -->|2. Parallel| Timeline[🕐 Timeline Agent]
    Orch -->|2. Parallel| Contra[⚔️ Contradiction Agent]
    Orch -->|3. Sequential| Legal[⚖️ Legal Analyst]
    Orch -->|4. Sequential| Brief[📋 Brief Writer]
    
    Clerk --> Gemini[Gemini 2.x API]
    Timeline --> Gemini
    Contra --> Gemini
    Legal --> Gemini
    Brief --> Gemini
    
    Orch --> DB[(Neon Postgres)]
    Orch --> Cache[Demo Cache JSON]
    
    Cache -->|Offline Mode| UI
    
    style Clerk fill:#f59e0b
    style Contra fill:#ef4444
    style Gemini fill:#3b82f6
    style DB fill:#10b981
    style Cache fill:#8b5cf6