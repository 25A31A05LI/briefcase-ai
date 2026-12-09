# Mentor Questions — Deeper Than Judge Questions

Judges ask "does it work?" Mentors ask "will it survive reality?"

---

## 🔴 Business / Product Questions

### Q1. "Who's your beachhead customer?"

**Answer:**
> *"Solo criminal defense lawyers and legal aid NGOs. Both have the same pain — overwhelming case volume with no software. Solo lawyers can afford ₹2,500/month; NGOs get it free as a pilot, and become our credibility story for enterprise."*

---

### Q2. "What stops a big player from building this in 2 weeks?"

**Answer:**
> *"Nothing technically — but they won't. Legal is vertical, sales-driven, and requires UNBELIEVABLE trust-building. OpenAI builds horizontal platforms; they don't do bespoke legal compliance. Our moat isn't the code, it's the domain knowledge encoded in the prompts, the citation architecture, and eventually the firm relationships."*

---

### Q3. "How do you make money after the pilot?"

**Answer:**
> *"Three tiers: Free for 3 cases/month, Pro at ₹2,500/month, Enterprise for firms with on-prem deployment. TAM is roughly 1.5 million registered advocates in India — even 1% capture at Pro pricing is ~₹45 crore ARR."*

---

## 🟡 Technical Questions

### Q4. "How did you get such fast pipeline timing?"

**Answer:**
> *"Decomposed the dependency graph. Clerk must run on all docs first — but each document is independent, so we parallelize with asyncio.gather. Timeline and Contradiction both only need Clerk output — parallelize again. Legal and Brief are sequential because Brief needs everything. The full graph is 4 layers, and each layer is maximally parallel."*

---

### Q5. "Why a fixed 5-agent graph instead of autonomous agent spawning?"

**Answer:**
> *"Fixed graphs are debuggable. If a run fails, you know exactly which stage. Autonomous spawning sounds impressive but creates attribution nightmares — when the output is wrong, you can't tell which agent made the mistake. For legal use, traceability is non-negotiable."*

---

### Q6. "What happens when Gemini changes the model? This happened during your build."

**Answer:**
> *"We lived through it — 2.0-flash deprecated mid-build. Solution: fallback chain in config. Three model names in `gemini_models`. If Google retires one, we swap the string. The pipeline is model-agnostic — any Gemini-compatible API works. When we migrate to Vertex AI for compliance, the code changes by one line."*

---

## 🟢 Positioning Questions

### Q7. "Why not KanoonSathi-style consumer legal rights? Bigger market."

**Answer:**
> *"Because consumer legal rights is a chatbot category — dozens of teams are already there, and it's technically shallow. Criminal case analysis is what actually saves lawyers 2 weeks per case — high-value, defensible, deep. We build what no one else is building."*

---

### Q8. "What would you do with ₹10 lakh in funding tomorrow?"

**Answer:**
> *"Three priorities: (1) hire one part-time criminal lawyer as a domain consultant — every prompt needs defensive validation, (2) get 3 real pilot firms to test on live case files under NDA, (3) migrate to Vertex AI for compliance. No hiring engineers yet — the code works. Domain validation and compliance are the bottlenecks."*

---

### Q9. "Would you open source the prompts?"

**Answer:**
> *"The prompts, sure — the value is the orchestration and citation architecture. If someone uses our prompts to build a competitor, they still need our pipeline, UI, and legal relationships. Open prompts build credibility; the product builds the moat."*

---

## 🚨 The Meta-Question (Expect This)

### Q10. "Why should I remember you tomorrow?"

**Pause. Do not rush. Then:**

> *"Because we identified a real problem the legal industry actually has — reading 500-page case files is not a made-up pain, it's months of undertrial delay. We built the full stack in 8 hours — not a mockup. And we've built it with the kind of engineering rigor that gets you to production: fallback chains, cancellation, testing. The fundamentals are here. The question is how fast we can scale, not whether we can."*

**This is your conversion moment. Deliver it slowly.**