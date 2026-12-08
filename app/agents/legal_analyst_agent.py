"""
Agent 4: Legal Analyst — explains charges in plain language.

Restricted to sections ACTUALLY found in the charge sheet — it
explains, it does not invent charges.
"""

from typing import Any

from app.agents.base_agent import BaseAgent

PROMPT_TEMPLATE = """You are a legal research AI assistant for Indian criminal law.

Extracted case facts (from the Clerk Agent):
{clerk_summaries}

Based ONLY on the charges/sections found in those documents:
1. List every legal section mentioned and explain each in plain,
   simple language an accused person could understand
2. For each charge, list the elements the prosecution MUST prove
3. Suggest general defense angles commonly relevant to these charge types

Rules:
- Only discuss sections that appear in the extracted facts. Never invent charges.
- Clean markdown output with clear headings.
- End with exactly this line:
  "Disclaimer: AI-generated legal information, not legal advice. Verify with a qualified advocate."
"""


class LegalAnalystAgent(BaseAgent):
    name = "legal_analyst"
    label = "Legal Analyst"
    expects_json = False  # markdown output

    def build_prompt(self, context: dict) -> str:
        return PROMPT_TEMPLATE.format(
            clerk_summaries=context.get("clerk_summaries", "[]")
        )

    def post_process(self, parsed: Any, context: dict) -> str:
        return str(parsed)