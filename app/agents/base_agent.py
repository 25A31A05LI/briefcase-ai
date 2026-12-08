"""
BaseAgent — shared machinery for all specialist agents.

Each concrete agent only defines:
  - name / label (for status streaming)
  - prompt_template (its specialist instructions)
  - expects_json (dict/list vs free markdown)

The base class handles: Gemini call, JSON extraction, retries,
and timing — so every agent is ~30 lines of pure legal logic.
"""

import logging
import time
from abc import ABC, abstractmethod
from typing import Any

from app.core.exceptions import AgentError, JsonParseError
from app.core.gemini_client import generate
from app.utils.json_utils import extract_json

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    name: str = "base"
    label: str = "Base Agent"
    expects_json: bool = True  # False for markdown-producing agents

    @abstractmethod
    def build_prompt(self, context: dict) -> str:
        """Build this agent's specialist prompt from pipeline context."""

    def post_process(self, parsed: Any, context: dict) -> Any:
        """Optional hook to reshape/validate output. Default: passthrough."""
        return parsed

    async def run(self, context: dict, files: list | None = None) -> dict:
        """
        Execute the agent. Returns:
        {
          "agent": name, "ok": bool, "elapsed_seconds": float,
          "data": parsed output (or raw text), "error": str | None
        }
        Never raises — a failed agent returns ok=False so the
        pipeline can continue with the remaining agents.
        """
        started = time.perf_counter()
        prompt = self.build_prompt(context)

        try:
            raw = await generate(prompt, files=files)

            if self.expects_json:
                try:
                    data = extract_json(raw)
                except JsonParseError:
                    # One repair attempt: ask Gemini to reformat strictly
                    logger.warning("%s: first output not JSON, retrying strict", self.name)
                    repair_prompt = (
                        prompt
                        + "\n\nCRITICAL: Return ONLY valid JSON. "
                          "No markdown fences, no commentary, no explanation."
                    )
                    raw = await generate(repair_prompt, files=files)
                    data = extract_json(raw)
            else:
                data = raw  # markdown agents keep text as-is

            data = self.post_process(data, context)
            elapsed = time.perf_counter() - started
            logger.info("%s completed in %.1fs", self.name, elapsed)
            return {
                "agent": self.name,
                "ok": True,
                "elapsed_seconds": round(elapsed, 1),
                "data": data,
                "error": None,
            }

        except (AgentError, JsonParseError) as exc:
            elapsed = time.perf_counter() - started
            logger.error("%s failed after %.1fs: %s", self.name, elapsed, exc)
            return {
                "agent": self.name,
                "ok": False,
                "elapsed_seconds": round(elapsed, 1),
                "data": [] if self.expects_json else "",
                "error": str(exc),
            }