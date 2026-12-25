"""U6 Help. Seam: help_sections(settings) -> sections of text. No Streamlit involved."""
from dataclasses import replace
from pathlib import Path

from hitwit.helptext import help_sections
from hitwit.settings import load_settings

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = load_settings(ROOT / "settings.toml")

CUSTOM = replace(
    SETTINGS,
    clock_seconds=45,
    hit_margin_novice=7,
    hit_margin_expert=4,
    base_score=11,
    points_per_hit_left=3,
    points_per_second_left=2,
    hint_cost=9,
    expert_multiplier=3,
    expert_window_size=4,
)


def full_text(settings) -> str:
    return "\n".join(
        f"{s.title}\n" + "\n".join(s.lines) for s in help_sections(settings)
    )


def test_S12_AC1_help_covers_goal_levels_hits_hints_clock_and_score_in_order():
    assert [s.title for s in help_sections(SETTINGS)] == [
        "Goal",
        "Levels",
        "Hits",
        "Hints",
        "Clock",
        "Score",
    ]


def test_S12_AC1_every_section_has_text():
    for section in help_sections(SETTINGS):
        assert section.lines, section.title
        assert all(line.strip() for line in section.lines), section.title


def test_S12_AC1_help_names_both_levels():
    levels = next(s for s in help_sections(SETTINGS) if s.title == "Levels")
    text = " ".join(levels.lines)
    assert "Novice" in text and "Expert" in text


def test_S12_AC2_the_default_numbers_appear_in_the_right_sections():
    sections = {s.title: " ".join(s.lines) for s in help_sections(SETTINGS)}
    assert "120 seconds" in sections["Clock"]
    assert "6 spare hits" in sections["Hits"] and "3 spare hits" in sections["Hits"]
    assert "miss 6 times on Novice or 3 times on Expert" in sections["Hits"]
    assert "one hit for each different letter" in sections["Hits"]
    assert "costs 100 points" in sections["Hints"]
    assert "6 letters at a time" in sections["Levels"]
    score = sections["Score"]
    assert "500" in score and "50 for each hit left" in score
    assert "10 for each second left" in score and "100 for each hint" in score
    assert "multiplied by 2" in score


def test_S12_AC2_changing_a_setting_changes_the_help():
    sections = {s.title: " ".join(s.lines) for s in help_sections(CUSTOM)}
    assert "45 seconds" in sections["Clock"]
    assert "7 spare hits" in sections["Hits"] and "4 spare hits" in sections["Hits"]
    assert "miss 7 times on Novice or 4 times on Expert" in sections["Hits"]
    assert "costs 9 points" in sections["Hints"]
    assert "4 letters at a time" in sections["Levels"]
    score = sections["Score"]
    assert "11" in score and "3 for each hit left" in score
    assert "2 for each second left" in score and "9 for each hint" in score
    assert "multiplied by 3" in score


def test_S12_AC2_no_default_number_is_left_behind_after_a_change():
    text = full_text(CUSTOM)
    assert "120" not in text
    assert "500" not in text
    assert "100 points" not in text
