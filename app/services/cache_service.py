"""
Cache service — offline demo backup.

Saves analysis results to demo_cache.json so demos work even if
Gemini/Neon are unreachable during judging.
"""

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

CACHE_FILE = Path("demo_cache.json")


def save_result(result: dict) -> bool:
    """Save analysis result to local JSON file."""
    try:
        CACHE_FILE.write_text(json.dumps(result, indent=2, ensure_ascii=False))
        logger.info("Result cached to %s", CACHE_FILE)
        return True
    except Exception as exc:
        logger.error("Cache save failed: %s", exc)
        return False


def load_cached_result() -> dict | None:
    """Load cached result (for offline demos)."""
    if not CACHE_FILE.exists():
        return None
    try:
        return json.loads(CACHE_FILE.read_text())
    except Exception as exc:
        logger.error("Cache load failed: %s", exc)
        return None