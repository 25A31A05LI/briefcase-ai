"""
Gemini client wrapper — the single gateway to the AI brain.

Every agent calls Gemini through this module. Benefits:
- One place to configure model, retries, timeouts
- One place to swap models if needed
- Testable independently of agent logic
"""
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import asyncio
import logging

import google.generativeai as genai

from app.config import settings
from app.core.exceptions import AgentError

logger = logging.getLogger(__name__)

# Configure the SDK once at import time
genai.configure(api_key=settings.gemini_api_key)

# Shared generation config — low temperature for factual legal analysis
GENERATION_CONFIG = genai.GenerationConfig(
    temperature=0.2,       # factual, deterministic outputs (not creative)
    max_output_tokens=8192,
)


def get_model() -> genai.GenerativeModel:
    """Return a configured GenerativeModel instance."""
    return genai.GenerativeModel(
        model_name=settings.gemini_model,
        generation_config=GENERATION_CONFIG,
    )


async def generate(prompt: str, files: list | None = None) -> str:
    """
    Send a prompt (optionally with uploaded Gemini file objects) and
    return the response text. Runs the blocking SDK call in a thread
    so FastAPI stays async.

    Raises AgentError after all retries are exhausted.
    """
    model = get_model()
    content = [prompt, *files] if files else [prompt]

    last_error: Exception | None = None
    for attempt in range(1, settings.max_agent_retries + 1):
        try:
            response = await asyncio.to_thread(model.generate_content, content)
            text = (response.text or "").strip()
            if not text:
                raise AgentError("Gemini returned an empty response.")
            return text
        except AgentError:
            raise
        except Exception as exc:  # SDK/network/rate-limit errors
            last_error = exc
            wait = 2 ** attempt  # 2s, 4s, 8s — exponential backoff
            logger.warning(
                "Gemini call failed (attempt %d/%d): %s. Retrying in %ds...",
                attempt, settings.max_agent_retries, exc, wait,
            )
            await asyncio.sleep(wait)

    raise AgentError(
        f"Gemini call failed after {settings.max_agent_retries} attempts: "
        f"{last_error}"
    )