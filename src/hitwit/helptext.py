"""Help screen text (U6). Every number comes from settings, so Help cannot drift from the rules.

Pure Python with no Streamlit import (ADR 0002).
"""
from __future__ import annotations

from dataclasses import dataclass

from hitwit.settings import Settings


@dataclass(frozen=True)
class HelpSection:
    title: str
    lines: tuple[str, ...]


def help_sections(settings: Settings) -> tuple[HelpSection, ...]:
    s = settings
    return (
        HelpSection(
            "Goal",
            (
                "Guess the hidden word or phrase, one letter at a time.",
                "Pick a topic, then a level. Reveal every letter before your hits "
                "or your time run out.",
            ),
        ),
        HelpSection(
            "Levels",
            (
                "Novice shows all 26 letters at once.",
                f"Expert shows only {s.expert_window_size} letters at a time. "
                "Scroll left and right to find the letter you want.",
            ),
        ),
        HelpSection(
            "Hits",
            (
                "Every guess uses one hit, whether it is right or wrong.",
                "You start with one hit for each different letter in the answer, plus "
                f"{s.hit_margin_novice} spare hits on Novice or {s.hit_margin_expert} spare hits "
                "on Expert.",
                f"So you can miss {s.hit_margin_novice} times on Novice or "
                f"{s.hit_margin_expert} times on Expert and still win.",
                "Spaces and punctuation are shown for you and do not count.",
            ),
        ),
        HelpSection(
            "Hints",
            (
                "Press the bulb to see a hint. Each answer has two hints, shown one at a time.",
                f"Each hint costs {s.hint_cost} points.",
            ),
        ),
        HelpSection(
            "Clock",
            (f"You have {s.clock_seconds} seconds for each game.",),
        ),
        HelpSection(
            "Score",
            (
                f"A solved game scores {s.base_score}, plus {s.points_per_hit_left} for each "
                f"hit left, plus {s.points_per_second_left} for each second left, "
                f"minus {s.hint_cost} for each hint used. The score is never below 0.",
                f"On Expert, the score is multiplied by {s.expert_multiplier}.",
                "If your hits or your time run out first, the score is 0.",
            ),
        ),
    )
