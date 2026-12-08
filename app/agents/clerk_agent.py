"""
Agent 1: The Clerk — classifies each document and extracts key facts.

Runs once per uploaded document. Everything it extracts is grounded:
key facts carry the exact quote they came from.
"""

from typing import Any

from app.agents.base_agent import BaseAgent

PROMPT_TEMPLATE = """You are a meticulous legal document clerk AI working on an Indian criminal case.

Analyze the attached document: "{filename}"

Return ONLY valid JSON (no markdown fences, no commentary) with this exact schema:
{{
  "doc_type": "FIR | Witness Statement | Charge Sheet | Medical Report | Evidence List | Court Order | Other",
  "summary": "2-3 sentence plain-language summary of what this document is and says",
  "parties": ["every person mentioned with their role, e.g. 'Rohan Verma - accused'"],
  "key_facts": ["the 5-10 most important factual claims, each including the exact quoted line from the document"],
  "dates_times": ["every date and time mentioned with what happened then"],
  "locations": ["every location mentioned"],
  "evidence_items": ["any physical or digital evidence mentioned"],
  "charges_or_sections": ["any legal sections, acts, or charges mentioned"]
}}

Rules:
- Extract ONLY what is actually written in the document. Never invent facts.
- Quote exactly — do not paraphrase inside key_facts.
- If a field has no content, return an empty list."""


class ClerkAgent(BaseAgent):
    name = "clerk"
    label = "Document Clerk"
    expects_json = True

    def build_prompt(self, context: dict) -> str:
        return PROMPT_TEMPLATE.format(filename=context["filename"])

    def post_process(self, parsed: Any, context: dict) -> dict:
        """Attach the filename so downstream agents know the source."""
        if isinstance(parsed, dict):
            parsed["filename"] = context["filename"]
        return parsed