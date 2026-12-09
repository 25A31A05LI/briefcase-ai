# Phase 2 Metrics — Numbers Judges Remember

Print this and keep it in front of you. Every number is provable.

---

## 📊 System Metrics

| Metric | Value | Proof |
|--------|-------|-------|
| **Total pipeline time** (5 docs) | ~90-170s | Live run / cached video |
| **Clerk parallel speedup** | 150s → 30s (5×) | Log from Stage 1 |
| **Timeline+Contradiction parallel speedup** | ~60s → 30s | Log from Stage 2+3 |
| **DB records currently** | 17+ cases | `GET /cases` |
| **API endpoints** | 8 REST + 1 WebSocket | `/docs` |
| **Tests passing** | 10/10 | `pytest tests/test_json_utils.py -v` |
| **Lines of backend code** | ~1,800 | `wc -l app/**/*.py` |
| **Lines of frontend code** | ~700 | `wc -l frontend/office.js` |
| **Agent prompts** | 5 specialized | `app/agents/*.py` |
| **Model fallback chain length** | 3 models | `app/config.py` |
| **Files in demo case** | 5 | `demo_data/` |
| **Contradictions detected** | 3-5 per run | Verified live |

---

## 🎯 The Impact Frame

If a judge asks "why does this matter":

> *"5 crore pending cases in India. 7 in 10 prisoners are undertrials. Reading a 500-page case file takes a lawyer 1-3 weeks. We compress that reading into 90 seconds with verifiable citations. That's ~13,000× the speed, and every finding is traceable to a page and a quote."*

---

## ⚡ The Speed Proof

If a judge asks "is 90 seconds actually fast":

> *"A junior lawyer billing at ₹2,000/hour would charge ~₹80,000 to read this file over a week. We do it for ₹15 in API cost. Not replacing them — letting them skip the reading and start strategizing."*