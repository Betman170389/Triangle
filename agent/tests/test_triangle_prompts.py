"""Unit tests for Triangle's India-exclusive prompts."""

from __future__ import annotations

from src.triangle_prompts import INDIAN_STARTER_PROMPTS, TRIANGLE_SYSTEM_PROMPT


def test_triangle_prompt_mentions_india_rules() -> None:
    for term in ("Triangle", "NSE", "BSE", "NFO", "NIFTY", "INR", "Asia/Kolkata", "SEBI"):
        assert term in TRIANGLE_SYSTEM_PROMPT
    assert len(INDIAN_STARTER_PROMPTS) >= 3
    assert all("title" in p and "prompt" in p for p in INDIAN_STARTER_PROMPTS)
