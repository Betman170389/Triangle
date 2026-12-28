"""India-only filter registry for Desk roles, team templates, and skills.

Separates NSE/BSE/NFO-relevant capabilities from inherited global, China-A,
HK, US-filing, and crypto/DeFi modules so Triangle's UI and agent pickers stay
focused exclusively on Indian markets.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

# Roles excluded in India-only mode (crypto/DeFi & non-Indian specific).
EXCLUDED_ROLES: frozenset[str] = frozenset(
    {
        "crypto_derivatives",
        "crypto_onchain",
        "defi_protocol",
    }
)

# Desk team templates excluded in India-only mode.
EXCLUDED_TEMPLATES: frozenset[str] = frozenset(
    {
        "crypto_research_lab",
        "crypto_trading_desk",
        "global_allocation_committee",
        "global_equities_desk",
    }
)

# Skills excluded in India-only mode (US/China/HK/crypto-specific connectors & rules).
EXCLUDED_SKILLS: frozenset[str] = frozenset(
    {
        "adr-hshare",
        "akshare",
        "ashare-pre-st-filter",
        "ccxt",
        "chanlun",
        "crypto-derivatives",
        "defi-yield",
        "eastmoney",
        "edgar-sec-filings",
        "hk-connect-flow",
        "liquidation-heatmap",
        "okx-market",
        "onchain-analysis",
        "stablecoin-flow",
        "token-unlock-treasury",
        "tushare",
        "us-etf-flow",
        "vnpy-export",
    }
)

_AGENT_SRC = Path(__file__).resolve().parent


def filter_india_roles(names: Iterable[str]) -> list[str]:
    """Return sorted role names suitable for Indian market workflows."""
    return sorted(n for n in names if n not in EXCLUDED_ROLES)


def filter_india_templates(names: Iterable[str]) -> list[str]:
    """Return sorted Desk template names suitable for Indian market workflows."""
    return sorted(n for n in names if n not in EXCLUDED_TEMPLATES)


def filter_india_skills(names: Iterable[str]) -> list[str]:
    """Return sorted skill names suitable for Indian market workflows."""
    return sorted(n for n in names if n not in EXCLUDED_SKILLS)


def _list_yaml_stems(directory: Path) -> list[str]:
    if not directory.is_dir():
        return []
    return [p.stem for p in directory.glob("*.yaml")]


def _list_dir_names(directory: Path) -> list[str]:
    if not directory.is_dir():
        return []
    return [p.name for p in directory.iterdir() if p.is_dir() and not p.name.startswith(".")]


def get_india_registry_summary(base_dir: Path | None = None) -> dict[str, object]:
    """Scan Desk roles, templates, and skills and return India-filtered lists."""
    root = _AGENT_SRC if base_dir is None else base_dir
    all_roles = _list_yaml_stems(root / "desk" / "roles")
    all_templates = _list_yaml_stems(root / "desk" / "templates")
    all_skills = _list_dir_names(root / "skills")

    india_roles = filter_india_roles(all_roles)
    india_templates = filter_india_templates(all_templates)
    india_skills = filter_india_skills(all_skills)

    return {
        "roles": india_roles,
        "templates": india_templates,
        "skills": india_skills,
        "counts": {
            "roles_india": len(india_roles),
            "roles_total": len(all_roles),
            "templates_india": len(india_templates),
            "templates_total": len(all_templates),
            "skills_india": len(india_skills),
            "skills_total": len(all_skills),
        },
        "excluded": {
            "roles": sorted(EXCLUDED_ROLES),
            "templates": sorted(EXCLUDED_TEMPLATES),
            "skills": sorted(EXCLUDED_SKILLS),
        },
    }
