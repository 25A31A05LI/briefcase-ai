"""Tests for the JSON extraction utility — pure logic, no API needed."""

import pytest

from app.core.exceptions import JsonParseError
from app.utils.json_utils import extract_json


def test_parses_clean_json_object():
    assert extract_json('{"a": 1, "b": "x"}') == {"a": 1, "b": "x"}


def test_parses_clean_json_array():
    assert extract_json('[1, 2, 3]') == [1, 2, 3]


def test_strips_json_markdown_fence():
    raw = '```json\n{"doc_type": "FIR", "severity": "High"}\n```'
    assert extract_json(raw) == {"doc_type": "FIR", "severity": "High"}


def test_strips_plain_markdown_fence():
    raw = '```\n[1, 2]\n```'
    assert extract_json(raw) == [1, 2]


def test_ignores_prose_before_and_after():
    raw = 'Here is the analysis you requested:\n{"found": true}\nHope this helps!'
    assert extract_json(raw) == {"found": True}


def test_handles_nested_json():
    raw = '{"outer": {"inner": [1, {"deep": "yes"}]}}'
    result = extract_json(raw)
    assert result["outer"]["inner"][1]["deep"] == "yes"


def test_handles_array_with_prose():
    raw = 'The contradictions are: [{"id": 1}, {"id": 2}] as shown.'
    assert extract_json(raw) == [{"id": 1}, {"id": 2}]


def test_raises_on_empty_string():
    with pytest.raises(JsonParseError):
        extract_json("")


def test_raises_on_pure_prose():
    with pytest.raises(JsonParseError):
        extract_json("Sorry, I could not analyze this document.")


def test_raises_on_broken_json():
    with pytest.raises(JsonParseError):
        extract_json('{"unclosed": "brace"')