
---

## 📄 4. `evaluation_phase2/03_HARD_QA.md` — The 10 Hardest Questions

```markdown
# Phase 2 Hard Q&A — The Questions That Decide Winners

Phase 1 questions were vision. Phase 2 questions are engineering. These are harder.

---

## 🔴 Engineering Depth

### Q1. "Show me exactly where the agent orchestration happens."

**Answer:**
Open `app/orchestrator/pipeline.py` → scroll to `PipelineOrchestrator.run()`.

> *"Line 87 onwards: Stage 0 uploads all files in parallel, Stage 1 gathers 5 Clerk children concurrently, Stage 2 and 3 run Timeline and Contradiction simultaneously via `asyncio.gather`. Each stage saves partial results to Neon before moving on. Nine status events stream to the UI in real-time. This is the entire agentic orchestration — 250 lines, no framework."*

---

### Q2. "How do you prevent an LLM from returning garbage JSON?"

**Answer:**
Open `app/utils/json_utils.py` → `extract_json()`.

> *"Three-layer parser: (1) direct `json.loads`, (2) strip markdown fences, (3) find the outermost balanced `{}` block using a stack that respects strings. If all fail, `BaseAgent` retries once with 'Return ONLY valid JSON' appended. We wrote 10 tests against real-world messy outputs. If the retry also fails, the agent returns `ok=False` — the pipeline continues with the rest."*

---

### Q3. "Why not use LangChain or CrewAI? Isn't that the standard?"

**Answer:**

> *"Deliberate. LangChain and CrewAI add abstraction for problems we don't have — chains, memory, arbitrary tool routing. We have a fixed 5-agent graph with well-defined dependencies. A `PipelineOrchestrator` class is 250 lines, has zero magic, and every failure is traceable to a specific `await`. Fewer moving parts = faster debugging during a hackathon. If we needed dynamic agents tomorrow, we'd still write it ourselves — the abstraction cost outweighs the benefit at this scale."*

---

### Q4. "How do you handle API failures? Show me the code."

**Answer:**
Open `app/core/gemini_client.py` → `generate()`.

> *"Three models in `settings.gemini_models`. Each gets 3 retries with exponential backoff (2s, 4s, 8s). A 429 or 503 hops to the next model. If all fail, `AgentError` bubbles up — the pipeline catches it at the stage level, emits a `failed` status, and continues with the remaining agents. The Brief Writer still gets whatever survived."*

---

### Q5. "What's in your database? Why JSONB?"

**Answer:**
Open `app/db/models.py` → `Case` model.

> *"Two tables: `cases` and `case_documents`. Agent outputs live in JSONB columns (`documents_summary`, `timeline`, `contradictions`) — because we need both flexibility and queryability. A judge can run: `SELECT title FROM cases WHERE jsonb_array_length(contradictions) > 3`. That's not possible with plain text columns. Not possible with a rigid relational schema without 20 join tables. JSONB is the right tool."*

---

### Q6. "How does the frontend know when an agent finishes?"

**Answer:**
Open `frontend/office.js` → `handleStatus()`.

> *"The pipeline emits a JSON status event after every stage, on the `status_callback`. `websocket_analyze()` forwards it to the browser. `handleStatus()` receives it with the run's `myToken` — a monotonic counter for cancellation. It calls `setBadge()` to update the visual state, `startScene()` to trigger animation, and enqueues a `handoff()` to the next desk. No polling, no timers guessing — event-driven."*

---

## 🟡 Product Judgment

### Q7. "How is this an MVP? What would a real lawyer use?"

**Answer:**

> *"The full flow — upload, run, receive case brief, download — is complete. A lawyer could use it today to compress case-file reading from weeks to minutes. We're not claiming to replace them; we're the first-pass reading. The screenshots, the video, and the GitHub repo demonstrate this isn't a demo — it's a working product."*

---

### Q8. "Synthetic data — how do you know it works on real cases?"

**Answer:**

> *"Real criminal case files are legally protected — victim/witness identities, active investigations. Synthetic data lets us demonstrate real behavior without violating privacy. Our agents are prompt-driven, not trained on data — they work on any PDF that follows standard Indian legal document formatting. That's exactly what real cases are."*

---

### Q9. "What's a scenario where your system would fail?"

**Answer:**

> *"Two clear ones: (1) hand-written scanned documents where OCR fails silently — Gemini would classify them incorrectly. We mitigate with a 'confidence' field on the Clerk output, but the lawyer has to verify. (2) Cases with no contradictions — a case that's textbook-clean would give us an empty contradictions array. That's a legitimate outcome, but easy for a demoer to mistrust."*

---

### Q10. "What would you build next if you had another week?"

**Answer:**

> *"Three priorities: (1) Indian Kanoon integration — pull precedents from 5M+ judgments into the UI. (2) Chunked processing for 500+ page cases — currently the context fits, but for consistency we should chunk-document-extract-then-merge. (3) Auth + on-prem deployment for a real pilot with a legal aid NGO. Each is about a week of engineering."*

---

## 🎯 The Answer That Wins

If a judge asks anything you don't know for certain:

> *"I don't have a firm answer, but here's how I'd think about it — [one sentence]. We noted it in the roadmap."*

Judges score honesty + engineering intuition higher than fluent bluffing. **Never invent an answer.**