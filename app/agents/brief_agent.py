"""
Agent 5: Brief Writer — compiles everything into the final case brief.

Input: outputs of all four previous agents.
Output: a structured markdown brief a lawyer can actually use Monday morning.
"""

from typing import Any

from app.agents.base_agent import BaseAgent

PROMPT_TEMPLATE = """You are a senior legal brief writer.

You are given the complete analysis of an Indian criminal case:

DOCUMENT SUMMARIES:
{clerk_summaries}

TIMELINE:
{timeline}

CONTRADICTIONS FOUND:
{contradictions}

LEGAL ANALYSIS:
{legal_analysis}

Compile a complete CASE BRIEF in clean markdown with these exact sections:

# Case Brief
## 1. Case Snapshot (3 sentences)
## 2. Parties Involved
## 3. Summary of Allegations
## 4. Evidence Inventory (table: item, source document)
## 5. Key Timeline Events (top 8, each with its source)
## 6. Critical Contradictions Found (each with BOTH conflicting quotes)
## 7. Strengths of the Prosecution Case
## 8. Weaknesses / Defense Opportunities
## 9. Recommended Next Steps for the Defense Team

Rules:
- Cite the source document for every claim like [Source: filename].
- Base everything on the provided analysis — never invent facts.
- End with exactly this line:
  "Disclaimer: AI-generated legal information, not legal advice. Verify with a qualified advocate."
"""


class BriefAgent(BaseAgent):
    name = "brief"
    label = "Brief Writer"
    expects_json = False  # markdown output

    def build_prompt(self, context: dict) -> str:
        return PROMPT_TEMPLATE.format(
            clerk_summaries=context.get("clerk_summaries", "[]"),
            timeline=context.get("timeline", "[]"),
            contradictions=context.get("contradictions", "[]"),
            legal_analysis=context.get("legal_analysis", ""),
        )

    def post_process(self, parsed: Any, context: dict) -> str:
        return str(parsed)