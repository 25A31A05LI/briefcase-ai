# Phase 2 Self-Check — Run at 1:45 PM

Ninety minutes before judges arrive, verify everything.

---

## 🖥️ Laptop 1 (Judge-Facing)

- ☐ `uvicorn app.main:app --reload` running, ✅ DB initialized in logs
- ☐ Tab 1: `/ui` — Demo Mode tested once, works
- ☐ Tab 2: `/docs` — FastAPI autodocs loads
- ☐ Tab 3: `/cases` — returns 17+ records
- ☐ Tab 4: `console.neon.tech` — DB dashboard, SQL editor ready
- ☐ Brightness 100%, sleep disabled
- ☐ Charger plugged in

## 🖥️ Laptop 2 (Reference)

- ☐ VS Code open, tabs for:
  - `app/orchestrator/pipeline.py`
  - `app/core/gemini_client.py`
  - `app/db/models.py`
  - `app/api/routes.py`
  - `frontend/office.js`
- ☐ Terminal 1: uvicorn running (already shown above)
- ☐ Terminal 2: Free for commands
- ☐ `pytest tests/test_json_utils.py -v` — 10/10 pass
- ☐ `python make_demo_cache.py` — cache present
- ☐ `evaluation_phase2/` folder visible in Explorer

## 📄 Physical

- ☐ Printout: `01_CODE_MAP.md` (your cheat sheet)
- ☐ Printout: `04_METRICS.md` (numbers to cite)
- ☐ Printout: `02_LIVE_API_RUNBOOK.md` (2-min sequence)
- ☐ Water bottle
- ☐ Backup demo video on desktop

## 🎯 Personal Prep

- ☐ Rehearse the **"Isn't this just ChatGPT?" answer** once (out loud)
- ☐ Rehearse the **"How does orchestration work?" answer** once
- ☐ Know where each of the 15 code-map items lives
- ☐ Know your real numbers: 17 cases, 10 tests, 90-170s pipeline

## 🔋 Emergency

- ☐ Backup API key in `.env.backup` (ready to swap)
- ☐ Phone hotspot connected to laptop 2
- ☐ `demo_cache.json` exists (~45KB)
- ☐ Demo Mode tested IN THE LAST 30 MINUTES

---

## ⚠️ Do NOT Do These

- ❌ Refactor code in Phase 2. It will break.
- ❌ Add new features. Phase 3 is polish.
- ❌ Run 5 live pipelines without need — burns quota.
- ❌ Delete `demo_cache.json` (your safety net).
- ❌ Debug in front of judges. Switch tabs instead.

---

## 🎯 The 3 Things to Have Ready at 2:00 PM Sharp

1. **`GET /cases`** — 17 records proven
2. **Demo Mode** — works end-to-end
3. **Contradiction agent code** — the file you'll open when asked "how does it find conflicts?"

**Everything else is answerable by opening a file or a tab. You've built this. Now show it.**