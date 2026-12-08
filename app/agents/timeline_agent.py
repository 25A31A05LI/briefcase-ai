"""
Agent 2: Timeline Builder — reconstructs the case chronologically.

Lawyers currently build these BY HAND over days. Ours cites sources
for every single event.
"""

from typing import Any

from app.agents.base_agent import BaseAgent

PROMPT_TEMPLATE = """You are a case timeline reconstruction AI for an Indian criminal case.

You are given ALL case documents plus the Clerk Agent's extracted facts:
{clerk_summaries}

Build ONE chronological timeline of every event: events before the crime,
the crime itself, investigation steps, arrests, medical findings.

Return ONLY valid JSON (no markdown fences) — an array of objects:
[
  {{
    "date": "date or 'Unknown'",
    "time": "time or 'Unknown'",
    "event": "what happened (one sentence)",
    "source_doc": "filename it comes from",
    "source_quote": "the exact line supporting this event"
  }}
]

Rules:
- Sort chronologically. Unknown times go last with date "Unknown".
- If two documents give CONFLICTING times for the same event, list BOTH
  events separately — do NOT resolve conflicts yourself.
- Every event MUST have a source_doc and exact source_quote."""


class TimelineAgent(BaseAgent):
    name = "timeline"
    label = "Timeline Builder"
    expects_json = True

    def build_prompt(self, context: dict) -> str:
        return PROMPT_TEMPLATE.format(
            clerk_summaries=context.get("clerk_summaries", "[]")
        )

    def post_process(self, parsed: Any, context: dict) -> list:
        return parsed if isinstance(parsed, list) else []