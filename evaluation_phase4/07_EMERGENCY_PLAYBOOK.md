# Emergency Playbook — Everything That Can Fail, and What To Do

Memorize this. Print one copy. Keep it near the demo laptop (visible only to team, not judges).

---

## 🚨 If the Demo Fails During Judging

### The 3-Second Rule

You have **3 seconds** to react before judges sense panic.

| Second | Action |
|--------|--------|
| 0 | Freeze — do not click randomly |
| 1 | Say *"Let me switch to our cached version"* |
| 2 | Demo Driver closes current tab |
| 3 | Demo Driver opens the cached/bank tab |

**NEVER say:** *"Oh no"*, *"That's weird"*, *"It was working a minute ago"*

**ALWAYS say:** *"Let me switch to our cached version."*

---

## 📊 The Failure → Recovery Matrix

| Failure | Detection | Recovery | Judge-Facing Line |
|---------|-----------|----------|-------------------|
| **Cinematic UI won't load** | Blank screen on `/ui` | Open `/ui` again in incognito OR run `streamlit run frontend.py` (fallback UI) | *"Let me switch to the simpler demo view."* |
| **Demo Mode says "No cache"** | Alert message on click | Run `python make_demo_cache.py` (30 sec) then re-click | *"One moment — rebuilding our cached demo."* |
| **Server crashed** | `ERR_CONNECTION_REFUSED` | Restart `uvicorn app.main:app --reload` | *"Backend restarting — one moment."* |
| **Gemini 429 (if live)** | Red errors in logs | Immediately switch to Demo Mode | *"Rate-limited on live — let me show you the cached version."* |
| **Reset doesn't work** | Agents stuck mid-animation | Refresh the page (`F5`) | *"Let me refresh."* |
| **Report modal doesn't appear** | Animation ends, no modal | Refresh and click Demo Mode again | *"Running it once more."* |
| **Report content is empty** | Modal appears with no contradictions | Session state issue — click Reset → Demo Mode | *"Fresh run for you."* |
| **Projector doesn't work** | Judges can't see screen | Present from laptop as "the judge" sits next to you | *"Come closer — I'll walk you through it here."* |
| **Wifi drops (offline teams)** | Judges expect Demo to work anyway | Click Demo Mode — it works offline | *"This is exactly why we built offline mode."* |
| **Quota exhausted (no live demo)** | 429 on any call | Demo Mode only | *"We're protecting our quota for the final round."* |
| **Something genuinely broken** | Nothing works | Play `demo_video_final.mp4` fullscreen | *"Here's the video we recorded this morning of the full system."* |

---

## 🎯 The Backup Hierarchy (Memorize the Order)

If **A** fails → **B** → if B fails → **C** → if C fails → **D**

### Level A: Live Demo Mode
- `/ui` open, click 🎬 Demo Mode
- Full cinematic plays
- **This should work 95% of the time**

### Level B: Cached Video
- `demo_video_final.mp4` on Desktop
- Double-click, play fullscreen
- **Judges see the exact same content, just prerecorded**

### Level C: Screenshot Walkthrough
- Open `evaluation_phase4/media/screenshots/`
- Show 01_ui_wide → 02_demo_mid → 03_report
- Narrate each step
- **Judges get the story with visual proof**

### Level D: Verbal + GitHub
- *"Let me walk you through what we built. Here's the GitHub repo — you can see the pipeline in pipeline.py and the UI in office.js. The demo video will be on our laptop if you have time after this."*
- **This is the last resort, but still scores decently**

---

## 🎤 The Lines That Save You

**Memorize these exact phrases.** They buy you time, they reassure judges, they show competence.

### If Something Just Broke
> *"Let me switch to our cached version — we built offline mode for exactly this."*

### If the Demo is Slow to Load
> *"While that loads, let me tell you what you'll see — 5 agents cross-examining a case file..."* (continue talking, judges don't mind 3-5 sec)

### If a Judge Points Out a Bug
> *"Great catch — I'll note that for after the round."*  
*(Do NOT debug in front of them. Note it. Move on.)*

### If a Question Stumps You
> *"I don't have a firm answer there, but here's how I'd think about it — [one sentence]. That's something we'd want to validate with a domain expert."*

### If Time is Running Out
> *"I could go deeper, but I know your time is limited — what's the most important thing I can clarify?"*

### If a Judge Seems Disengaged
> *"Would you like to see the demo, or would a code walkthrough be more valuable?"*  
*(Offer choice — they'll re-engage)*

---

## 🚨 The Three Things You Do NOT Do

### 1. Do NOT say "It was working a minute ago"
- Judges assume it never worked. Confidence erodes immediately.
- **Say instead:** "Let me switch to our cached version."

### 2. Do NOT debug in front of judges
- Do not open terminal, do not fix code, do not refresh twice.
- **Say instead:** "Let me switch to our cached version." (move to next tab fast)

### 3. Do NOT blame the venue/network
- Even if the WiFi genuinely died, it sounds like an excuse.
- **Say instead:** "This is why we built offline mode" (turn failure into feature)

---

## 🎯 The Recovery Mindset

**Your project is genuinely impressive.** No single failure — not 429s, not a broken demo — undoes 8 hours of building real multi-agent orchestration, a cinematic UI, and a working database layer.

The team that wins isn't the team where nothing breaks. It's the team that **handles breaks like professionals**.

- Broken demo + calm recovery + good pitch = **HIGH score**
- Perfect demo + nervous presenter + fumbled answers = **LOW score**

Your recovery is worth more than your code. Act accordingly.

---

## 🧘 The Breathing Reset

If you feel panic rising mid-judging:

1. **Pause talking.** (3 seconds feels like 10 — that's fine)
2. **Breathe in 5 seconds. Out 5 seconds.**
3. Say: *"Let me switch to our cached version."*
4. Click.

**This works. It's not superstition. Slowing down for 5 seconds prevents 60 seconds of fumbling.**