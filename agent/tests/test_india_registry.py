"""Unit tests for Triangle's India-only Desk roles, templates, and skills filter."""

from __future__ import annotations

from src.india_registry import (
    EXCLUDED_ROLES,
    EXCLUDED_SKILLS,
    EXCLUDED_TEMPLATES,
    get_india_registry_summary,
)


def test_india_registry_filters_non_india_items() -> None:
    summary = get_india_registry_summary()
    assert summary["counts"]["roles_india"] > 20
    assert summary["counts"]["templates_india"] > 20
    assert summary["counts"]["skills_india"] > 60

    assert not (set(summary["roles"]) & EXCLUDED_ROLES)
    assert not (set(summary["templates"]) & EXCLUDED_TEMPLATES)
    assert not (set(summary["skills"]) & EXCLUDED_SKILLS)

    assert "equity_research" in summary["roles"]
    assert "options_analysis" in summary["roles"]
    assert "strategy-generate" in summary["skills"]
    assert "shadow-account" in summary["skills"]
