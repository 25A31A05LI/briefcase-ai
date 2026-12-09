# ⚖️ BriefCase AI

**Multi-Agent Criminal Case File Intelligence**

> Built for the AI & Automation Hackathon — Agentic Workflows Track.

---

## 🎯 The Problem

A single Indian criminal case file can contain **500+ pages** — FIR, charge sheet, 10–30 witness statements, medical reports, case diaries, and other legal documents.

A defense lawyer must read the entire bundle to:
- Build a chronological timeline.
- Identify contradictions between witness statements.
- Analyze evidence and supporting documents.
- Understand applicable legal provisions.
- Prepare an effective case strategy.

India has approximately **5 crore pending cases**, and **7 out of every 10 prisoners are undertrials** — waiting for their cases to be resolved.

A contradiction buried deep inside hundreds of pages can be difficult to identify through manual review.

**The challenge:** Important information gets buried in massive case files, increasing the time and effort required for legal preparation.

---

## 💡 The Solution

**BriefCase AI** is an AI-powered multi-agent system where **5 specialized AI agents** work together like a legal research team.

| Agent | Role | Output |
|---|---|---|
| 📥 **Clerk** | Reads and classifies every document | Structured JSON with quoted facts |
| 🕐 **Timeline Builder** | Reconstructs chronological events | Date/time-sorted timeline |
| ⚔️ **Contradiction Detective** | Compares documents and identifies inconsistencies | Conflicts with source quotes and severity |
| ⚖️ **Legal Analyst** | Explains charges in plain language | Legal analysis (BNS/BNSS sections) |
| 📋 **Brief Writer** | Compiles all agent outputs | Complete case brief |

### ⭐ Our Key Innovation

Every important AI-generated insight includes its source reference.

Example:

`[Source: Witness Statement 2, Page 3]`

This allows lawyers to verify findings against the original documents instead of manually searching through hundreds of pages.

---

## 🎬 Demo Modes

### 🎬 Offline Demo Mode

**Recommended for hackathon evaluation.**

Uses cached analysis data with:
- Zero API calls.
- No internet dependency.
- Pre-generated analysis results.
- Interactive cinematic demonstration.

**How to run:**

1. Start the server:

   `uvicorn app.main:app --reload`

2. Open:

   `http://127.0.0.1:8000/ui`

3. Click **🎬 Demo Mode**.

**Why Offline Demo Mode?**

Live AI systems can experience API rate limits, network failures, and service interruptions.

Demo Mode provides a reliable way to demonstrate the system without depending on external cloud infrastructure.

### 🔴 Live Mode

Upload 5 PDF documents and execute the complete 5-agent analysis pipeline.

- Real-time document processing.
- AI-powered analysis.
- Chronological timeline generation.
- Contradiction identification.
- Legal analysis and case brief generation.

**Estimated processing time:** 90–170 seconds, depending on API and network conditions.

**Requirements:**
- Valid `GEMINI_API_KEY`
- Internet connection.

---

## 🏗️ System Architecture

```text
┌──────────────────────────────────────────────────────────┐
│              FRONTEND: PIXI.JS CINEMATIC UI               │
│          2D Law Office | Animated AI Agents               │
└────────────────────────┬─────────────────────────────────┘
                         │
                  WebSocket /ws/analyze
                         │
┌────────────────────────▼─────────────────────────────────┐
│                BACKEND: FASTAPI                           │
│                                                          │
│                PIPELINE ORCHESTRATOR                     │
│                                                          │
│  ┌─────────┐  ┌──────────┐  ┌──────────────┐             │
│  │  Clerk  │→ │ Timeline │→ │ Contradiction│             │
│  │  Agent  │  │  Builder │  │  Detective   │             │
│  └─────────┘  └──────────┘  └──────────────┘             │
│                                      │                   │
│                                      ▼                   │
│                           ┌────────────────┐             │
│                           │ Legal Analyst  │             │
│                           └────────────────┘             │
│                                      │                   │
│                                      ▼                   │
│                           ┌────────────────┐             │
│                           │  Brief Writer  │             │
│                           └────────────────┘             │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │ Gemini API   │  │ Neon Postgres│  │ Demo Cache    │  │
│  │ AI Engine    │  │ Database     │  │ Offline Mode  │  │
│  └──────────────┘  └──────────────┘  └───────────────┘  │
└──────────────────────────────────────────────────────────┘
```

**Full technical documentation:**
- [ARCHITECTURE.md](./ARCHITECTURE.md)
- [SCHEMA.md](./SCHEMA.md)

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming Language | Python 3.12 | Backend development |
| Backend API | FastAPI + Uvicorn | API and WebSocket orchestration |
| AI Engine | Google Gemini | Document understanding and AI analysis |
| Database | Neon PostgreSQL | Persistent case storage |
| ORM | SQLAlchemy | Database operations |
| Data Validation | Pydantic | Structured agent outputs |
| Frontend | Pixi.js + Vanilla JavaScript | Cinematic 2D interface |
| Backup UI | Streamlit | Alternative demonstration interface |
| Testing | Pytest + HTTPX | Backend and API testing |

### Technologies Deliberately Avoided

- LangChain
- CrewAI
- Vector databases
- Separate OCR libraries
- Docker

**Design philosophy:** Keep the architecture lightweight, understandable, and reliable using specialized agents and direct Python orchestration.

---

## 📁 Project Structure

```text
briefcase-ai/
│
├── app/
│   ├── main.py
│   ├── config.py
│   │
│   ├── api/
│   │   └── routes.py
│   │
│   ├── agents/
│   │   └── 5 specialized AI agents
│   │
│   ├── orchestrator/
│   │   └── Pipeline orchestration
│   │
│   ├── db/
│   │   └── Database models and repository
│   │
│   ├── schemas/
│   │   └── Pydantic models
│   │
│   └── services/
│       └── File and cache services
│
├── frontend/
│   ├── index.html
│   └── office.js
│
├── tests/
│
├── demo_data/
│   └── Synthetic demo PDFs
│
├── make_demo_cache.py
├── demo_cache.json
├── requirements.txt
├── .env.example
├── README.md
├── ARCHITECTURE.md
└── SCHEMA.md
```

---

## 🚀 Quick Start

Follow these steps to run BriefCase AI locally.

### 1. Clone the Repository

```bash
git clone https://github.com/25A31A05LI/briefcase-ai.git

cd briefcase-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your `.env` file using `.env.example`.

Configure:

```env
GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=your_neon_database_url
```

### 5. Start the Backend Server

```bash
uvicorn app.main:app --reload
```

### 6. Open the Application

| Page | URL | Purpose |
|---|---|---|
| Main UI | http://127.0.0.1:8000/ui | Cinematic interface |
| API Docs | http://127.0.0.1:8000/docs | Interactive API documentation |

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service information |
| GET | `/docs` | Interactive API documentation |
| WS | `/ws/analyze` | Live agent status streaming |
| GET | `/analyze/{id}` | Complete analysis result |
| GET | `/analyze/{id}/contradictions` | Contradiction results |
| GET | `/cases` | Historical case list |
| GET | `/demo-cache` | Offline demo data |
| GET | `/ui` | Cinematic frontend |

---

## 🛡️ Reliability Features

BriefCase AI focuses on reliability in both online and offline environments.

1. **Multi-model fallback:** Attempts alternative supported Gemini models when the primary model is unavailable.
2. **Exponential Backoff:** Retries failed requests with increasing delays.
3. **Offline Demo Mode:** Uses cached results without requiring API calls.
4. **Graceful Database Degradation:** Allows analysis to continue when the database is unavailable, while skipping persistence.
5. **Token-based Cancellation:** Prevents outdated processing runs from continuing after a reset.

---

## ⚖️ Ethical Design

BriefCase AI is designed as a legal document intelligence assistant, not a replacement for lawyers or judges.

Our principles:

- **Not Legal Advice:** AI-generated information is for research and assistance only.
- **Human-in-the-Loop:** Lawyers retain control over legal decisions and case strategy.
- **Privacy Awareness:** Synthetic demonstration documents are used instead of real victim or witness information.
- **Source Verification:** Important findings include references to their original documents.
- **Responsible AI:** AI-generated findings must be independently verified before being used in legal proceedings.

---

## 👥 Team

**Team BriefCase AI**

1. Y H D RAMAKRISHNA
2. G S D S S KOUSHIK
3. P RAM KIRAN

---

## 📜 License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

## 🌟 Our Vision

**Making legal document analysis faster, more organized, and more accessible through AI.**

⚖️ **BriefCase AI — Turning Hundreds of Pages into Actionable Legal Intelligence.**