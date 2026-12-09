# Code Map — Where Is X?

Memorize this. If a judge asks "where is Y implemented?" — you answer in 3 seconds and open the exact file + line.

---

## 🎯 The 15 Questions They'll Actually Ask

| "Show me..." | Answer | File | Function |
|--------------|--------|------|----------|
| How agents are orchestrated | Pipeline class | `app/orchestrator/pipeline.py` | `PipelineOrchestrator.run()` |
| How the contradiction agent finds conflicts | Its prompt | `app/agents/contradiction_agent.py` | `PROMPT_TEMPLATE` |
| How model fallback works | Multi-model chain | `app/core/gemini_client.py` | `generate()` |
| How files get uploaded to Gemini | Async upload | `app/services/file_service.py` | `upload_to_gemini()` |
| How DB is structured | SQLAlchemy models | `app/db/models.py` | `Case`, `CaseDocument` |
| How a case is saved | Repository pattern | `app/db/case_repository.py` | `save_case()` |
| How the API is defined | FastAPI routes | `app/api/routes.py` | `router` |
| How live status streams to UI | WebSocket handler | `app/api/routes.py` | `websocket_analyze()` |
| How the frontend receives status | WS client | `frontend/office.js` | `startBtn.onclick` → `ws.onmessage` |
| How reset kills running animations | Token-based cancellation | `frontend/office.js` | `softReset()` + `runToken` |
| How agent handoffs animate | Choreographed queue | `frontend/office.js` | `handoff()` |
| How demo mode works | Cached playback | `frontend/office.js` | `demoBtn.onclick` |
| How the DB can fail without breaking the app | Graceful degradation | `app/db/case_repository.py` | try/except wrapper |
| How JSON from LLM is parsed safely | Bulletproof parser | `app/utils/json_utils.py` | `extract_json()` |
| How tests validate the system | Test suite | `tests/` | `test_json_utils.py`, `test_db.py`, etc. |

---

## 🔥 The 3 "Hot Paths" — Memorize These

If a judge says "walk me through what happens when I click Start Analysis," trace this exact path:

### Hot Path 1: Upload → Agents → Result

frontend/office.js: startBtn.onclick
→ FileReader converts PDFs to base64
→ new WebSocket(ws://.../ws/analyze)
→ server: app/api/routes.py websocket_analyze()
→ PipelineOrchestrator.run(files, status_callback)
→ upload_many() [parallel in file_service.py]
→ asyncio.gather(clerk.run × 5) [parallel in pipeline.py]
→ asyncio.gather(timeline.run, contradiction.run) [parallel again]
→ legal.run [sequential]
→ brief.run [sequential]
→ case_repository.save_case() [to Neon]
→ cache_service.save_result() [to demo_cache.json]
→ emit "complete" event → frontend
→ UI: finale() → report modal


### Hot Path 2: WebSocket Live Status

pipeline.py emit() calls status_callback
→ routes.py websocket_analyze status_callback
→ websocket.send_json(status)
→ frontend office.js: ws.onmessage
→ handleStatus(ev, myToken)
→ setBadge(id, state) — updates UI badge
→ startScene(id, myToken) — triggers animation
→ camera director responds via setInterval


### Hot Path 3: Fallback Chain

gemini_client.py generate(prompt)
→ loop over settings.gemini_models = [flash, flash-lite, 3.8]
→ 3 attempts per model with 2/4/8s backoff
→ if 503/429/404 → next model
→ if all fail → AgentError → pipeline marks agent as failed
→ Brief/etc still proceed with partial results


---

## 🎯 Code Quality Signals

When you open a file, judges look for:

| Signal | Where You Show It |
|--------|-------------------|
| Type hints | All files use `list[tuple[str, bytes]]`, `dict \| None` |
| Docstrings | Every public function has one |
| Async done right | `asyncio.gather`, `asyncio.to_thread` for blocking calls |
| Repository pattern | `app/db/case_repository.py` — DB access isolated |
| Custom exception hierarchy | `app/core/exceptions.py` |
| Prompt engineering | 5 prompts in separate agent files |
| Testing | `pytest` — 10/10 pass on `tests/test_json_utils.py` |