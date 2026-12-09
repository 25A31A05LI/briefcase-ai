# Round 1 Evaluation Package — BriefCase AI

**Team:** [Your team name]
**Event:** AI & Automation Hackathon
**Judging Criteria Covered:** Repo initialization · Schema design · Prototype wiring · Offline & Online modes

---

## 🎯 Print These (Physical Copies for Judges)

| Document | Copies | Purpose |
|----------|--------|---------|
| `01_ONE_PAGER.md` → PDF | **10** | Hand to every judge — leave-behind artifact |
| `02_ARCHITECTURE.md` → PDF | **3** | Show system design depth |
| `03_SCHEMA.md` → PDF | **3** | Show DB design rigor |
| `10_PHYSICAL_CHECKLIST.md` | **1** | Internal team use |

## 💾 On Laptop (Not Printed)

| File | Use |
|------|-----|
| `04_AGENT_PROMPTS.md` | Show judges the actual prompts (proves engineering) |
| `05_RELIABILITY.md` | Answer "what if it fails?" with confidence |
| `06_TEST_EVIDENCE.md` | Proof the system works |
| `07_DEMO_SCRIPT.md` | 90-second pitch — memorize |
| `08_JUDGE_QA.md` | 15 anticipated questions with answers |
| `09_ROADMAP.md` | "What's next?" answers |
| `media/demo_video.mp4` | Backup if live demo fails |
| `media/screenshots/` | Evidence judges can visually verify |

## 🔗 Live URLs (Have These Tabs Open)

| Tab | URL | Shows |
|-----|-----|-------|
| 1 | `http://127.0.0.1:8000/ui` | 🎬 Cinematic UI + Demo Mode |
| 2 | `http://127.0.0.1:8000/docs` | FastAPI auto-generated API docs |
| 3 | `http://127.0.0.1:8000/cases` | Database persistence proof |
| 4 | `github.com/25A31A05LI/briefcase-ai` | Repo + commits history |
| 5 | `console.neon.tech` | Neon Postgres dashboard |

---

## ⏱️ Judge Visit Sequence (90 seconds)

1. **Hand one-pager** (5 sec)
2. **Orientation sentence** → *"5 agents read a 500-page case file in 90 seconds"* (10 sec)
3. **Point to architecture diagram** (on second monitor or printed) (15 sec)
4. **Click Demo Mode** → cinematic plays (30 sec)
5. **Point during animation** → *"It caught the witness contradiction — see, red shirt vs black jacket, both quotes cited"* (15 sec)
6. **Report appears → hand off** with Q&A ready (15 sec)

---

## ✅ Pre-Check (Do at 10:45 AM Before Judges Arrive)

- ☐ Backend running (`uvicorn app.main:app --reload`)
- ☐ `/ui` open in Tab 1, Demo Mode ready
- ☐ Demo Mode tested once, works
- ☐ Printouts ready (10 one-pagers, 3 architecture)
- ☐ Demo video on laptop (backup)
- ☐ Backup `.env` with second API key ready
- ☐ Phone hotspot connected & tested
- ☐ Laptop charger plugged in
- ☐ Team has read `07_DEMO_SCRIPT.md` and `08_JUDGE_QA.md`
- ☐ Water bottle on desk (you'll be talking a lot)