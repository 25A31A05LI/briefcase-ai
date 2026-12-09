# Build Tasks — What to Do Between Mentor Visits

Between mentor visits, you'll have 5-15 minute windows. Don't waste them. These are small improvements that compound.

---

## 🟢 HIGH-IMPACT (Do These First)

### Task 1: Test Run 1 Demo Mode Cleanly (5 min)
- Open `/ui` in an incognito window (fresh state)
- Click Demo Mode
- Watch the full run
- Note any visual glitch. Fix if trivial.
- **Why:** judges will use a fresh browser. Fresh window = realistic test.

---

### Task 2: Add "Metrics" section to README (10 min)
- Add a small table showing pipeline times, tests passing, etc.
- Use `04_METRICS.md` from Phase 2.
- **Why:** judges scan README quickly. A metrics table makes you look rigorous.

---

### Task 3: Pre-load 3 VS Code tabs (5 min)
- `app/orchestrator/pipeline.py`
- `app/core/gemini_client.py`
- `app/db/models.py`
- Scroll each to the relevant function.
- **Why:** when a mentor asks "show me X," you click one tab, not search.

---

### Task 4: Update One-Pager (15 min)
- Read `02_PROGRESS_UPDATE.md` from Phase 3.
- Update the one-pager's "Metrics" and "Tech Stack" sections.
- Regenerate PDF.
- Print 5 more copies.
- **Why:** the one-pager is your leave-behind. Keep it fresh.

---

### Task 5: Record a Fresh Demo Video (15 min)
- Open `http://127.0.0.1:8000/ui`
- Win+G to start recording
- Click Demo Mode
- Let it complete
- Save to `evaluation_phase3/media/demo_video_v2.mp4`
- **Why:** your Phase 1 video may be out of date if you fixed bugs.

---

## 🟡 MEDIUM-IMPACT (Do These If Time)

### Task 6: Add a `GET /health` Endpoint
```python
@router.get("/health")
async def health():
    return {"status": "ok", "time": time.time()}