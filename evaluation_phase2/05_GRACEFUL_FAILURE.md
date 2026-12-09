# Graceful Failure — Show, Don't Tell

Judges ask "what if it fails?" more than any other question. Here's how to prove resilience without breaking anything live.

---

## 🎯 The Safe "Chaos" Demo (Recommended)

**Do NOT actually break the internet or your DB in front of judges.** It's risky and unprofessional if it works half-way.

**Instead:** Open the code and point at the exact resilience layers.

### Layer 1: Model Fallback (30 sec)

**Action:** Open `app/core/gemini_client.py`, show lines 37-70.
**Say:** *"Free-tier endpoints fail. Here, we iterate through three models with exponential backoff. Google returning 503 today? We hop to `flash-lite`. Rate-limited on that? Hop to `3.8-flash`. If all three fail — which happened to us earlier — the pipeline marks the agent failed, but the rest continue."*

### Layer 2: Graceful DB Degradation (30 sec)

**Action:** Open `app/db/case_repository.py`, show a `try/except` block.
**Say:** *"If Neon is unreachable, save_case returns None and logs a warning. The analysis still completes in memory. It's cached to JSON for offline playback. Next time Neon is up, the write can be retried. No dependency means no single point of failure."*

### Layer 3: Frontend Cancellation (30 sec)

**Action:** Open `frontend/office.js`, find `softReset()` and `runToken`.
**Say:** *"Every run gets a token. Every async step checks `if (myToken !== runToken) return;`. When the judge hits Reset mid-animation, the token increments — every old promise silently returns. No state leaks, no orphaned animations. Production-grade cancellation."*

---

## 🎯 The Judge Reaction You Want

> *"So this could run at a real law firm?"*

**Answer:**

> *"Not yet — we'd need auth, on-prem deployment for compliance, and a chunking pipeline for 1,000-page cases. But the resilience is already there. If the internet drops, Demo Mode still runs. If the DB is down, analysis still works. If one model is overloaded, another takes over. That's the difference between a hackathon project and a prototype ready for a pilot."*

---

## 🚨 Emergency Recovery Playbook (Just in Case)

If something genuinely breaks during a demo:

| Breakage | Say This | Do This |
|----------|----------|---------|
| Backend hangs | *"Let me switch to our cached demonstration"* | Open a new tab → `/ui` → Demo Mode |
| Websocket fails | *"Live stream dropped — here's the DB record from earlier"* | Show `GET /cases/{id}` from any completed case |
| Neon errors | *"Regional DB hiccup — this is why we built offline mode"* | Demo Mode plays cached result |
| Quota exhausted | *"We've reserved our remaining quota for the final round — using Demo Mode now"* | Demo Mode |

**Never say "uh oh" or "that's weird". Say "here's the cached version" and keep moving. Confidence wins.**