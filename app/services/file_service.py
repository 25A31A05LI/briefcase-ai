"""
File service — the multi-modal gateway (google.genai SDK version).

Uploads PDFs/images to Gemini's File API, waits until ACTIVE,
and returns file reference objects agents attach to prompts.
"""

import asyncio
import logging
import tempfile
import time
from pathlib import Path
from typing import Any

from app.core.exceptions import FileProcessingError
from app.core.gemini_client import client

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
POLL_INTERVAL_SECONDS = 2
POLL_TIMEOUT_SECONDS = 60


async def upload_to_gemini(
    filename: str, content: bytes
) -> tuple[Any, str]:
    """
    Upload one file to Gemini. Returns (gemini_file, filename).
    """
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise FileProcessingError(
            f"Unsupported file type '{suffix}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}"
        )

    tmp_path: str | None = None
    try:
        # SDK needs a real filesystem path — write to temp
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        gemini_file = await asyncio.to_thread(client.files.upload, file=tmp_path)
        logger.info("Uploaded %s -> %s (state: %s)",
                    filename, gemini_file.name, gemini_file.state)

        # Poll until ACTIVE (Gemini processes files asynchronously)
        deadline = time.monotonic() + POLL_TIMEOUT_SECONDS
        while str(gemini_file.state).endswith("PROCESSING"):
            if time.monotonic() > deadline:
                raise FileProcessingError(
                    f"'{filename}' stayed PROCESSING for {POLL_TIMEOUT_SECONDS}s"
                )
            await asyncio.sleep(POLL_INTERVAL_SECONDS)
            gemini_file = await asyncio.to_thread(
                client.files.get, name=gemini_file.name
            )

        if not str(gemini_file.state).endswith("ACTIVE"):
            raise FileProcessingError(
                f"'{filename}' failed processing (state: {gemini_file.state})"
            )

        return gemini_file, filename

    except FileProcessingError:
        raise
    except Exception as exc:
        raise FileProcessingError(f"Failed to upload '{filename}': {exc}")
    finally:
        if tmp_path:
            Path(tmp_path).unlink(missing_ok=True)


async def upload_many(
    files: list[tuple[str, bytes]],
) -> list[tuple[Any, str]]:
    """Upload several files concurrently. One failure doesn't sink the rest."""
    results = await asyncio.gather(
        *(upload_to_gemini(name, data) for name, data in files),
        return_exceptions=True,
    )
    good, failed = [], []
    for (name, _), result in zip(files, results):
        if isinstance(result, Exception):
            logger.error("Upload failed for %s: %s", name, result)
            failed.append(name)
        else:
            good.append(result)
    if not good:
        raise FileProcessingError(f"All uploads failed: {', '.join(failed)}")
    return good