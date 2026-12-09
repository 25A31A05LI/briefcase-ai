# Phase 2 — Core Build & LLM Workflows

**Evaluation window:** 2:00 PM – 4:30 PM
**Focus:** Full-stack implementation · Agent workflows · MVP viability

---

## ⭐ The Phase 2 Shift

Phase 1: "What did you build?" → 90-second pitch.
Phase 2: "Show me HOW it works." → 10-15 minute technical deep-dive.

**Do not pitch again.** Judges already know the story. Now they want:
1. Live API proof
2. Code walkthrough
3. DB query proof
4. Failure mode reasoning

---

## 🎯 Where Everything Lives

| Phase 2 Focus | Your Asset | Where |
|---------------|-----------|-------|
| Full-stack proof | `/docs` → `/cases` → `GET /cases/{id}` | Browser tab 2 |
| Agent workflow proof | Pipeline code + live status stream | VS Code + WebSocket |
| DB persistence proof | Neon console + `/cases` endpoint | Browser tab 3 |
| Code quality proof | GitHub repo, 10 tests, docs | `github.com/25A31A05LI/briefcase-ai` |
| Multi-modal proof | PDF → Gemini file objects → JSON output | `/docs` upload flow |

---

## 🖥️ Recommended Screen Setup (2 Laptops)

**Laptop 1 (Judge-facing):**
- Tab 1: `http://127.0.0.1:8000/ui` — Cinematic UI
- Tab 2: `http://127.0.0.1:8000/docs` — Swagger API (interactive)
- Tab 3: `http://127.0.0.1:8000/cases` — DB list
- Tab 4: `console.neon.tech` — DB dashboard

**Laptop 2 (Your reference):**
- VS Code open with these files pre-loaded in tabs:
  - `app/orchestrator/pipeline.py` (stages)
  - `app/core/gemini_client.py` (fallback)
  - `app/db/models.py` (schema)
  - `frontend/office.js` (UI animation + cancellation)
- Terminal 1: `uvicorn app.main:app --reload` running
- Terminal 2: Free for commands / live tests

---

## 🧪 Live Proof Scripts (In Order of Use)

1. **30-second truth test** — hit `/cases/{id}`, prove DB real
2. **2-minute API walkthrough** — open `/docs`, show 8 endpoints
3. **Live pipeline** (if quota) — full 5-agent run with live event stream
4. **Code deep-dive** — VS Code navigation, answer "where is X"
5. **Failure mode** — point at code paths that handle errors (don't actually break it)