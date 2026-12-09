"""Cache service — offline demo backup (absolute path, UTF-8 safe)."""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Absolute path = works no matter the CWD
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CACHE_FILE = PROJECT_ROOT / "demo_cache.json"


def save_result(result: dict) -> bool:
    try:
        # FIX: explicit UTF-8 (Windows default cp1252 cannot encode '■', '₹', etc.)
        CACHE_FILE.write_text(
            json.dumps(result, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        logger.info("Result cached to %s", CACHE_FILE)
        return True
    except Exception as exc:
        logger.error("Cache save failed: %s", exc)
        return False


def load_cached_result() -> dict | None:
    if not CACHE_FILE.exists():
        return None
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.error("Cache load failed: %s", exc)
        return None