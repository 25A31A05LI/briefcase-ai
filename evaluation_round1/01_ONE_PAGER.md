# ⚖️ BriefCase AI

**Multi-Agent Criminal Case File Intelligence**

*A 5-agent AI system that reads 500-page criminal case files in 90 seconds*

---

## 🔴 The Problem

India has **~5 crore pending court cases**. Roughly **7 of 10 prisoners are undertrials** — waiting years for trial. Part of the delay isn't the courts — **it's the reading**.

A single criminal case file contains:
- FIR + charge sheet (50–200 pages)
- 10–30 witness statements
- Medical/forensic reports
- Case diaries, seizure memos

A defense lawyer must **read all of it** before they can even begin building strategy. That takes **1–3 weeks**.

The contradiction that wins cross-examination — *"Witness 1 said red shirt, Witness 2 said black"* — is often **buried on page 417**. Humans miss it when exhausted. Machines don't.

---

## 🟢 The Solution

**5 specialized AI agents** work like a real legal team:

| Agent | Role | Output |
|-------|------|--------|
| 📥 **Clerk** | Classifies & extracts | Structured JSON with exact quotes |
| 🕐 **Timeline Builder** | Reconstructs chronology | Event timeline, each cited |
| ⚔️ **Contradiction Detective** | Cross-examines documents | Conflicts + both quotes + severity |
| ⚖️ **Legal Analyst** | Explains charges in plain language | BNS/BNSS sections + defense angles |
| 📋 **Brief Writer** | Compiles case brief | 9-section report, download-ready |

**Every insight is cited** — `[Source: witness1.pdf, Page 2]` + exact quote. A lawyer verifies in **10 seconds** instead of re-reading for 10 hours.

---

## 🎯 Why It Wins

| Feature | Impact |
|---------|--------|
| **Multi-agent orchestration** | Each agent specializes — not one prompt doing everything |
| **Full-context reasoning** | 1M-token window fits the whole case — no fragment-by-fragment RAG |
| **Verifiable citations** | Trust through transparency, not blind AI faith |
| **Offline demo mode** | Cached playback works with zero internet — production reliability |
| **Human-in-the-loop** | AI compresses reading; the lawyer makes every decision |
| **Synthetic demo data** | Real case files are legally protected — we designed around this |

---

## 🛠️ Tech Stack

**Backend:** FastAPI + WebSocket · Python 3.12 · Async SQLAlchemy
**AI:** Google Gemini (1M-token context) · Multi-model fallback chain
**Database:** Neon serverless Postgres · JSONB for structured agent output
**Frontend:** Pixi.js cinematic 2D office (zero build tools) · Streamlit fallback
**Testing:** Pytest · 10+ tests · Live DB + API verification

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| **Case file reading** | ~90–170 seconds (5 documents) |
| **Human equivalent** | 1–3 weeks |
| **Speedup** | **~13,000×** |
| **Cost per case** | ₹0 (free tier) — production ~₹15/case |

---

## 🔗 Links

**GitHub:** github.com/25A31A05LI/briefcase-ai
**Docs:** `/docs` on running server · `ARCHITECTURE.md` · `SCHEMA.md`

---

**⚖️ Faster case prep = faster justice for 7/10 undertrial prisoners.**

*Disclaimer: AI-assisted legal document analysis. Not legal advice.*