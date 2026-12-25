"""The sentence a player can copy to share a score (S14-AC11). No Streamlit import (ADR 0002)."""
from __future__ import annotations

from hitwit.game import Level


def share_text(topic_label: str, level: Level, score: int) -> str:
    return f"I scored {score} on HIT WIT: {topic_label}, {level.value.title()}. Can you beat it?"
