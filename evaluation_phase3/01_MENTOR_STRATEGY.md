# Mentor Visit Strategy

Mentors walk around tables (in-person) or jump on breakouts (online). Each visit is **15-20 minutes**. Structure matters.

---

## 👥 Team Roles (Assign These Now)

| Role | Who | Responsibility |
|------|-----|----------------|
| **Presenter** | 1 person (usually the best speaker) | Delivers status + demo + answers high-level |
| **Note-taker** | 1 person | Writes down EVERY question and every suggestion verbatim |
| **Demo driver** | 1 person | Operates `/ui`, opens `/code`, does the clicking |
| **Deep technical** | 1 person (if 4+ team) | Only speaks when mentor asks specifics — otherwise silent |

**Rule:** Only the presenter talks 80% of the time. The other 20% is the demo driver or deep technical jumping in for one specific answer.

**Bad teams:** Everyone talks, no one listens, mentors get 5 minutes of noise.

**Winning teams:** One clear voice, two people taking notes, mentor leaves with 3 named people they remember.

---

## 🎬 The 15-Minute Mentor Visit Structure

### Minutes 0-1: THE OPENER (Do Not Skip This)

**Say exactly this** (or close):

> *"Hi [mentor name], I'm [your name], this is [teammates]. We built BriefCase AI — a multi-agent system that reads 500-page criminal case files in 90 seconds. Five agents: Clerk, Timeline, Contradiction Detective, Legal Analyst, Brief Writer. We've been iterating since morning — would you like to see the current state, or hear where we are first?"*

**Why this works:**
- Named your team (memorable)
- One sentence on what you built
- Offers choice (respects their time)
- Signals you're not just pitching at them

---

### Minutes 1-4: THE STATUS UPDATE

Use `02_PROGRESS_UPDATE.md`. Three minutes. Stop when the clock hits 4.

---

### Minutes 4-10: THE DEMO

Click **🎬 Demo Mode.** Let it run while the presenter speaks. Do not narrate every second of the animation. Pick 2-3 key moments to emphasize:

- *"Here — Clerk scans each document."* (2 sec)
- *"Now the Contradiction Detective catches the witness who said red shirt vs black jacket."* (5 sec — the star moment)
- *"Full brief compiles with download button."* (3 sec)

**Do NOT say** *"and now he's walking to the next desk"* — the animation speaks for itself. Narrating over it dilutes the impact.

---

### Minutes 10-14: THE QUESTIONS

Mentors will ask sharp questions. Have `03_TOUGH_QUESTIONS.md` memorized.

**When a mentor asks something technical**, your presenter answers. If they ask for code, the demo driver switches VS Code tabs fast — **do not scroll to find it, have the tabs pre-opened.**

---

### Minutes 14-15: THE CLOSE

**Say exactly this:**

> *"Before you go — two things. First, what's the one thing you'd change about this for a real legal-team pilot? Second, are there any introductions in your network that would help?"*

**Why this works:**
- "One thing you'd change" invites honest feedback (they feel heard)
- "Introductions" signals you're thinking about growth, not just winning
- Captures a specific action item you can apply before Phase 4

**Then:** Say thank you, hand them the one-pager (again — they lose them), and let them walk.

---

## 🧠 The Three Mentor Archetypes

### Archetype 1: The Business/Product Mentor

**Focuses on:** Market size, user acquisition, business model, wedge.

**Will ask:**
- "Who actually pays for this — the lawyer, the firm, or the court?"
- "What's your wedge — one use case to prove it, not 5?"
- "How do you handle the 'AI hallucination' legal risk?"

**Your answer:**
> *"Individual lawyers at small firms first — they have the most pain and no enterprise procurement. ₹2,500/month for unlimited cases. Legal aid NGOs are free pilot partners — they have the volume and zero budget for software."*

---

### Archetype 2: The Technical/Engineering Mentor

**Focuses on:** Architecture, scalability, tech stack choices, failure modes.

**Will ask:**
- "Why not just use LangChain?"
- "How does the 5-agent pipeline handle partial failure?"
- "What's your database look like?"

**Your answer:**
> *"Deliberately skipped LangChain — our agent graph is fixed, no dynamic routing, so 250 lines of clear Python beats a framework. When the model fails, we fall back through a 3-model chain with exponential backoff. Partial failure means the pipeline continues — Brief Writer still compiles from what survived."*

---

### Archetype 3: The "Real Industry" Mentor (Lawyer, Compliance, etc.)

**Focuses on:** Would a real practitioner use it? Legal/ethical issues.

**Will ask:**
- "Would a lawyer actually trust this?"
- "What about confidentiality of case files?"
- "Who's liable if it makes a mistake?"

**Your answer:**
> *"The lawyer makes every decision — we're the reading assistant, not the judgment engine. Every finding is cited to page + quote, so verification is 10 seconds not 10 hours. For confidentiality, we use synthetic data in demo, and production runs on-premise — the AI sees the file inside the firm's environment, not a public cloud."*

---

## ⚠️ The 5 Fatal Mistakes

| Mistake | Why It Kills |
|---------|--------------|
| ❌ Arguing with mentor feedback | Mentor memorizes you as "not coachable" → zero advocacy |
| ❌ Overwhelming with technical detail | Mentors are generalists — they want clarity, not depth |
| ❌ Sulking when the demo has issues | Judges see resilience; mentor sees maturity |
| ❌ Forgetting to ask a question | Mentor leaves thinking "they don't want my help" |
| ❌ Not writing feedback down | You'll forget 70% within 2 hours |