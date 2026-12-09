# Live API Runbook — Prove It's Real in 2 Minutes

Open these tabs in order.

---

## 🎯 The 2-Minute Full-Stack Proof

### Step 1: Prove the API exists (10 sec)

**Action:** Open `http://127.0.0.1:8000/`
**Say:** *"FastAPI auto-generated this documentation. Every endpoint is here — REST, WebSocket, static UI mount. Nine endpoint groups."*

---

### Step 2: Prove the DB has real data (15 sec)

**Action:** Open `http://127.0.0.1:8000/cases`
**Say:** *"Every case ever analyzed. Seventeen records right now, each with contradiction count and timestamp. This isn't a mockup — this is Neon Postgres."*

---

### Step 3: Prove one case is real (30 sec) ⭐ THE POWERFUL ONE

**Action:** Copy one `id` from `/cases`. In `/docs`, find `GET /cases/{case_id}`, click "Try it out", paste the id, Execute.

**Say:** *"Here's the full analysis of that case — five documents classified, nine timeline events, four contradictions with both quotes, full brief. This is the exact JSON the frontend received."*

**Judge's reaction:** *"It's not just showing me a UI — the data is really there."*

---

### Step 4: Show the WebSocket proof (20 sec)

**Action:** Open `http://127.0.0.1:8000/docs` → find WS `/ws/analyze` → click "Try it out".
**Say:** *"This is the streaming endpoint that powers the UI. It sends nine status events per pipeline run — upload, clerk, timeline, contradiction, legal, brief, plus complete."*

Then switch to browser DevTools → Network tab → "WS" filter → **Say:** *"If I run a new pipeline, you'd see each event arrive live."*

---

### Step 5: Show the DB from the source (20 sec)

**Action:** Switch to `console.neon.tech` → SQL Editor → run:
```sql
SELECT id, title, jsonb_array_length(contradictions) AS n
FROM cases ORDER BY created_at DESC LIMIT 5;