"""Formatting helpers for Telegram-friendly CMC Skill Hub reports."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any


def extract_text(content: Any) -> str:
    """Extract text from MCP tool content blocks or arbitrary JSON-like output."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
            else:
                parts.append(json.dumps(item, ensure_ascii=False, indent=2))
        return "\n\n".join(part for part in parts if part)
    return json.dumps(content, ensure_ascii=False, indent=2)


def telegram_report_from_skill_output(skill_output: Any) -> str:
    """Wrap raw skill output in a clean Telegram Markdown report shell.

    The CMC skill normally returns structured Markdown/YAML-like analysis. This
    helper preserves the skill's numbers verbatim while adding a stable report
    structure for sharing.
    """
    text = extract_text(skill_output).strip()
    timestamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    if not text:
        text = "No skill content returned."

    return (
        "**TL;DR**\n\n"
        "CMC Skill Hub returned the latest market overview for review. "
        "Use it as decision support, not as automatic trading advice. "
        "Check the detailed skill output below for the exact numbers and warnings.\n\n"
        "🚨 **Notable anomalies:**\n\n"
        "- Review the skill output for values marked as unusual, elevated, weak, or extreme.\n\n"
        "📰 **Macro News:**\n\n"
        "Market news should be read as context for risk, not as a standalone trade signal.\n\n"
        "- Watch for events that can move liquidity, rates, or broad investor risk appetite.\n\n"
        "———\n\n"
        "**Details**\n\n"
        "**👁️ Skill Output**\n\n"
        f"{text}\n\n"
        "💡 **Takeaway:** Treat the skill output as the source of truth. "
        "Watch the next data refresh and avoid overreacting to a single signal. "
        "If the view and risk limits align, size decisions conservatively.\n\n"
        f"🕐 {timestamp} · generated · confidence depends on source freshness"
    )
