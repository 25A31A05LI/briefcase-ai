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
```

*Renders automatically on GitHub. For local preview: paste into mermaid.live.*

---

## 🔄 Pipeline Execution

### Stage 0: File Upload (~5s)

All uploaded files → Gemini File API in parallel. Polls until `ACTIVE`. Stores handles for reuse.

### Stage 1: Clerk Agent (parallel, ~30s for 5 docs)

Each document gets its own Clerk instance — all run simultaneously via `asyncio.gather`. Each returns structured JSON: `doc_type`, `summary`, `key_facts` (with quotes), `dates_times`, etc.

**Why parallel:** Each doc is independent. Sequential would take 150s; parallel takes 30s.

### Stage 2 + 3: Timeline + Contradiction (parallel, ~30s)

These two agents **don't depend on each other** — both only need Clerk output.

- Timeline: builds chronological event list, each event cited
- Contradiction: cross-examines every document against every other

**Run as `asyncio.gather`** — saves ~30s vs sequential.

### Stage 4: Legal Analyst (~30s)

Depends on Clerk only. Explains charges in plain language, notes what prosecution must prove, suggests defense angles.

### Stage 5: Brief Writer (~30s)

Depends on everything. Compiles 9-section case brief with citations throughout.

---

## 📡 Status Streaming

Every stage emits a status event via `status_callback`:

```json
{
  "agent": "clerk",
  "label": "Document Clerk",
  "state": "working",
  "detail": "Analyzing 5 documents in parallel..."
}
```

The WebSocket route forwards these to the frontend. The frontend triggers animations, camera moves, badge updates.

**Key design:** the pipeline streams status before, after, AND on failure of each agent — the UI never has to guess.

---

## 🗄️ Data Model (see SCHEMA.md for details)

**Two tables:**

- `cases` — one row per analysis, JSONB columns for structured agent output
- `case_documents` — one row per uploaded document, cascade-deleted with case

**Why JSONB:** Agent outputs are nested structures (arrays of objects with quotes). JSONB stores them natively AND lets judges run SQL like:

```sql
SELECT title FROM cases
WHERE jsonb_array_length(contradictions) > 3;
```

---

## ⚡ Performance

| Stage | Time | Notes |
|-------|------|-------|
| Upload | ~5s | Parallel |
| Clerk | ~30s | 5 parallel |
| Timeline + Contradiction | ~30s | Parallel |
| Legal + Brief | ~60s | Sequential (dependent) |
| **Total** | **~90-170s** | Network/API-load dependent |

**Comparing to human:** 2 weeks of reading → 90 seconds of processing. **~13,000× speedup.**

---

## 🛡️ Resilience

| Failure Mode | Mitigation |
|---|---|
| Gemini model overloaded (503) | Fallback chain: flash → flash-lite → alternate flash |
| Rate limit (429) | Exponential backoff + Demo Mode fallback for demo |
| Gemini invalid key or offline | Demo Mode plays cached result |
| Neon unreachable | Analysis still runs; DB save logs warning and continues |
| Frontend reset mid-run | Token-based cancellation invalidates old runs permanently |

---

## 🎭 Frontend Architecture

Pixi.js 2D office with 5 desk-bound "agent" sprites. Events from WebSocket drive:

- **Scene behaviors:** clerk scans with magnifier, detective flips pages, legal compares books
- **Cinematic transitions:** camera pans, dutch angles, letterbox bars
- **Handoffs:** on agent completion, an avatar walks to next desk, drops a document, returns
- **Finale:** brief writer walks toward camera, throws a paper → fullscreen report

**Cancellation model:** global `runToken` increments on reset. Async loops copy the token and abort the moment it changes — no leaks even if a previous run is mid-animation.

---

## 🚫 What We Deliberately Skipped

| Temptation | Why we skipped |
|---|---|
| LangChain / CrewAI | Adds abstraction cost without demonstrated reliability; 5 functions in a class is clearer |
| Vector database (RAG) | 1M context window means whole case fits in one prompt; RAG would fragment contradictions |
| Docker / Kubernetes | Judges don't score infra; it adds failure surface |
| OCR libraries | Gemini reads scanned PDFs natively |

**Trade-off:** Simplicity over infrastructure. Correctness over speed of development.

---

## 🔮 Production Roadmap

- **Auth:** JWT + role-based (lawyer / firm admin)
- **Multi-tenant:** case isolation per firm
- **On-premise deployment:** Gemini via Vertex AI (compliance) or local model fallback
- **Indian Kanoon integration:** precedent search across 5M+ judgments
- **Chunked processing:** for >500-page bundles, split per section, then merge
- **Audit trail:** immutable log of every agent run + user action (legal requirement)
