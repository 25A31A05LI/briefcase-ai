"""
Gemini client wrapper — the single gateway to the AI brain.

Uses the current google.genai SDK (the old google.generativeai
package is deprecated and mishandles newer API keys on file uploads).
"""

import asyncio
import logging
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

from google import genai
from google.genai import types

from app.config import settings
from app.core.exceptions import AgentError

logger = logging.getLogger(__name__)

# Single shared client
client = genai.Client(api_key=settings.gemini_api_key)

GENERATION_CONFIG = types.GenerateContentConfig(
    temperature=0.2,       # factual, deterministic outputs (not creative)
    max_output_tokens=8192,
)


async def generate(prompt: str, files: list | None = None) -> str:
    """
    Send a prompt (optionally with uploaded file objects) and return
    response text.

    Reliability strategy:
    - Try each model in the fallback chain (free-tier overload is
      usually per-model — the lite variant is almost always free)
    - Exponential backoff between retries
    """
    content = [prompt, *files] if files else [prompt]

    last_error: Exception | None = None
    for model_name in settings.gemini_models:
        for attempt in range(1, settings.max_agent_retries + 1):
            try:
                response = await asyncio.to_thread(
                    client.models.generate_content,
                    model=model_name,
                    contents=content,
                    config=GENERATION_CONFIG,
                )
                text = (response.text or "").strip()
                if not text:
                    raise AgentError("Gemini returned an empty response.")
                logger.info("Generated with %s", model_name)
                return text
            except AgentError:
                raise
            except Exception as exc:
                last_error = exc
                wait = 2 ** attempt
                logger.warning(
                    "%s failed (attempt %d/%d): %s. Retrying in %ds...",
                    model_name, attempt, settings.max_agent_retries, exc, wait,
                )
                await asyncio.sleep(wait)
        logger.warning("Model %s exhausted — trying next in chain", model_name)

    raise AgentError(
        f"All models failed ({', '.join(settings.gemini_models)}). "
        f"Last error: {last_error}"
    )