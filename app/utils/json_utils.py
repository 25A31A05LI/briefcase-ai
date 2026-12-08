"""
Bulletproof JSON extraction from LLM responses.

LLMs rarely return clean JSON. Real outputs look like:
    "Here is the analysis: ```json {...} ``` Hope this helps!"

Strategy (in order):
1. Try parsing the text directly (best case).
2. Strip markdown fences and retry.
3. Locate the outermost {...} or [...] block and parse that.
"""

import json
import re
from typing import Any

from app.core.exceptions import JsonParseError


def _strip_markdown_fences(text: str) -> str:
    """Remove ```json ... ``` style fences if present."""
    match = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def _find_outermost_block(text: str) -> str | None:
    """
    Find the largest balanced {...} or [...] block in the text.
    Uses a stack so mixed nesting like [{...}, {...}] works correctly.
    Ignores brackets inside quoted strings.
    """
    start = -1
    stack: list[str] = []
    in_string = False
    escape = False
    pairs = {"{": "}", "[": "]"}
    closers = {"}", "]"}

    for i, ch in enumerate(text):
        # Skip characters inside strings (brackets in quotes are not structure)
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            continue

        if ch == '"':
            in_string = True
        elif ch in pairs:
            if not stack:
                start = i  # outermost block begins here
            stack.append(pairs[ch])
        elif ch in closers:
            if stack and ch == stack[-1]:
                stack.pop()
                if not stack and start != -1:
                    return text[start : i + 1]  # outermost block closed

    return None


def extract_json(text: str) -> Any:
    """
    Extract and parse JSON from messy LLM output.

    Returns the parsed object (dict or list).
    Raises JsonParseError if no valid JSON can be recovered.
    """
    if not text or not text.strip():
        raise JsonParseError("Empty response — nothing to parse.")

    # Attempt 1: direct parse
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    # Attempt 2: strip markdown fences
    stripped = _strip_markdown_fences(text)
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    # Attempt 3: find the outermost balanced block
    block = _find_outermost_block(stripped)
    if block:
        try:
            return json.loads(block)
        except json.JSONDecodeError:
            pass

    raise JsonParseError(
        f"Could not extract valid JSON from response "
        f"(first 120 chars): {text[:120]!r}"
    )