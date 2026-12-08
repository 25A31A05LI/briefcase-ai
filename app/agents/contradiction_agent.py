"""
Agent 3: Contradiction Detective — the star of the system.

Cross-examines every document against every other document. This is
what lawyers bill hours for: finding the red shirt / black jacket
conflict buried across 400 pages.
"""

from typing import Any

from app.agents.base_agent import BaseAgent

PROMPT_TEMPLATE = """You are an elite criminal defense investigator AI.

You are given ALL documents from an Indian criminal case plus extracted facts:
{clerk_summaries}

And the reconstructed timeline:
{timeline}

Cross-examine every document against every other document and find EVERY
factual contradiction, inconsistency, or gap. Check specifically:
1. Witness vs witness conflicts (clothing, counts of people, times, places)
2. Witness statements vs physical/medical evidence
3. FIR vs later statements (story changes)
4. Timeline impossibilities (person in two places, event order conflicts)
5. Identity or description mismatches
6. Missing evidence that should logically exist

Return ONLY valid JSON (no markdown fences) — an array:
[
  {{
    "title": "short contradiction title",
    "detail": "clear explanation of the conflict",
    "source_1_doc": "filename",
    "source_1_quote": "exact quote from that document",
    "source_2_doc": "filename",
    "source_2_quote": "exact quote from that document",
    "severity": "High | Medium | Low",
    "why_it_matters": "how a defense lawyer could use this in cross-examination"
  }}
]

Rules:
- Quote EXACTLY from the documents — never paraphrase the sources.
- Only report contradictions genuinely supported by the documents.
- If none exist, return []."""


class ContradictionAgent(BaseAgent):
    name = "contradiction"
    label = "Contradiction Detective"
    expects_json = True

    def build_prompt(self, context: dict) -> str:
        return PROMPT_TEMPLATE.format(
            clerk_summaries=context.get("clerk_summaries", "[]"),
            timeline=context.get("timeline", "[]"),
        )

    def post_process(self, parsed: Any, context: dict) -> list:
        if not isinstance(parsed, list):
            return []
        # Normalize severity so the UI color-coding never breaks
        for item in parsed:
            if isinstance(item, dict):
                sev = str(item.get("severity", "Medium")).capitalize()
                item["severity"] = sev if sev in ("High", "Medium", "Low") else "Medium"
        return parsed