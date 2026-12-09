
---

## 📄 4. `evaluation_phase4/03_STRESS_TEST.md` — Break It Before Judges Do

```markdown
# Stress Test — Kill It, Recover It, Prove It

**Run at 9:20 AM.** Judges WILL try to break your demo (with questions, not code). Your demo needs to survive.

---

## 🎯 The 5 Stress Scenarios

### Scenario 1: Kill Mid-Run Reset (30 sec)

**Action:**
1. Open `/ui`
2. Click **🎬 Demo Mode**
3. When the Clerk starts scanning (~5 sec in), click **↺ Reset**
4. Wait 15 seconds

**Pass:** Nothing continues. Everything resets to initial state.
**Fail:** If animations resume → the token-based cancellation broke. Everything else works, but note it in emergency playbook.

---

### Scenario 2: Network Disconnect Test (1 min) 🚨 THE BIG ONE

This is your killer feature. Prove it.

**Action:**
1. Open `/ui` — Demo Mode tested once already
2. **Turn OFF WiFi** (or disconnect hotspot — the judges' favorite failure scenario)
3. Click **🎬 Demo Mode**

**Pass:** Full cinematic plays. Report appears. Zero network.
**Fail:** The demo needs internet to load → you have an F12-cached page issue.

**Why this matters:** Judges often test offline mode. When the demo works without internet, you've just proven your reliability architecture is real, not just PPT slides.

**Say to judges:** *"Watch — I'm turning off the WiFi. [Click Demo Mode] Zero connection, full demo. This is why our architecture separates cached playback from live analysis."*

---

### Scenario 3: Server Restart Recovery (1 min)

**Action:**
1. With `/ui` open, kill the terminal running `uvicorn`
2. Refresh the page
3. See what happens

**Pass:** Page shows a "backend unreachable" message but the UI itself works for Demo Mode.
**Fail:** The page goes blank or shows a JS error.

**Important:** If the page goes blank, `Ctrl+F5` will fix it after server restarts. This is acceptable — judges will not refresh mid-demo.

---

### Scenario 4: Multiple Rapid Resets (30 sec)

**Action:**
1. Click **🎬 Demo Mode**
2. Reset at 3 seconds
3. Click **🎬 Demo Mode** again
4. Reset at 6 seconds
5. Click **🎬 Demo Mode** again
6. Let it run to completion

**Pass:** Each run is clean, no visual artifacts, no orphaned agents.
**Fail:** Agents leave trails, multiple animations overlap. Note it, but the demo is still presentable.

---

### Scenario 5: Fresh Files From Scratch (1 min)

**Action:**
1. Restart server
2. Open **fresh incognito** window → `/ui`
3. Click **🎬 Demo Mode** WITHOUT first doing anything else
4. This is the actual first impression a judge sees

**Pass:** Works immediately.
**Fail:** Requires some pre-setup (e.g., had to visit another page first).

**If it fails:** Judges will see your demo fail too. Fix before 9:40 (still before freeze for late changes IF this is critical).

---

## 🎯 The Backup Assets (Verify NOW)

Open these and confirm they exist:

| Asset | Path | Verified |
|-------|------|----------|
| Backup demo video | `evaluation_phase4/media/demo_video_final.mp4` or any previous recording | ☐ |
| Screenshots | `evaluation_phase4/media/screenshots/` (5-6 images) | ☐ |
| Cache file | `demo_cache.json` (should be >10KB) | ☐ |
| One-pager PDF | `evaluation_phase4/print/one_pager.pdf` | ☐ |

**If any are missing, create them NOW:**

### Fresh Demo Video (5 min)
1. Open `/ui` in incognito
2. Press `Win+G` (Xbox Game Bar) → click Record
3. Click **🎬 Demo Mode**
4. Let it complete
5. Press Stop → save as `evaluation_phase4/media/demo_video_final.mp4`

### Screenshots (3 min)
Capture these with `Win+Shift+S` and save to `evaluation_phase4/media/screenshots/`:
- `01_ui_wide.png` — Full office with 5 agents
- `02_demo_mid.png` — Mid-animation, contradiction working
- `03_report.png` — Report modal open
- `04_api_docs.png` — Swagger UI
- `05_github.png` — GitHub repo page

---

## 🎯 The Failure Matrix

| If this fails | Switch to this | Demo time cost |
|---------------|----------------|----------------|
| Live pipeline (429/quota) | Demo Mode | +0 sec — this IS the demo |
| Demo Mode (rare) | Play `demo_video_final.mp4` | +40 sec video |
| Video (rare) | Show `01_ui_wide.png` + verbally walk through | +20 sec talking |
| Backend (rare) | `frontend.py` Streamlit app as backup | +15 sec to launch |
| Everything | Explain architecture verbally, cite GitHub + screenshots | +30 sec |

**The chain exists. Memorize it. You will NOT be caught unprepared.**

---

## 🎯 Final Stress Test Sign-Off

After running all 5 scenarios, the demo driver says:

> *"Stress test passed. Demo survives reset, offline, restart. Backup video exists. Backup screenshots exist. I am ready."*

**If they can't say that, keep testing until 9:45. Then freeze anyway.**