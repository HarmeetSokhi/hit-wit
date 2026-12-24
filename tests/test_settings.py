"""S1: Settings in one place. Seam: load_settings(path) -> Settings."""
from pathlib import Path

import pytest

from hitwit.settings import SettingsError, load_settings

VALID = """\
clock_seconds = 120
hit_margin_novice = 6
hit_margin_expert = 3
base_score = 500
points_per_hit_left = 50
points_per_second_left = 10
hint_cost = 100
expert_multiplier = 2
expert_window_size = 6
"""


def write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "settings.toml"
    p.write_text(text)
    return p


def test_S1_AC1_loads_all_values(tmp_path):
    s = load_settings(write(tmp_path, VALID))
    assert s.clock_seconds == 120
    assert s.hit_margin_novice == 6
    assert s.hit_margin_expert == 3
    assert s.base_score == 500
    assert s.points_per_hit_left == 50
    assert s.points_per_second_left == 10
    assert s.hint_cost == 100
    assert s.expert_multiplier == 2
    assert s.expert_window_size == 6


def test_S1_AC3_missing_value_names_the_key(tmp_path):
    text = VALID.replace("hint_cost = 100\n", "")
    with pytest.raises(SettingsError, match="hint_cost"):
        load_settings(write(tmp_path, text))


def test_S1_AC3_wrong_type_names_the_key(tmp_path):
    text = VALID.replace("clock_seconds = 120", 'clock_seconds = "fast"')
    with pytest.raises(SettingsError, match="clock_seconds"):
        load_settings(write(tmp_path, text))


@pytest.mark.parametrize(
    "key,bad",
    [
        ("clock_seconds", 0),
        ("clock_seconds", -5),
        ("expert_window_size", 0),
        ("expert_window_size", 27),
        ("hit_margin_novice", -1),
        ("hint_cost", -1),
        ("expert_multiplier", 0),
    ],
)
def test_S1_AC3_out_of_range_value_is_rejected(tmp_path, key, bad):
    lines = [
        f"{key} = {bad}" if line.startswith(f"{key} =") else line
        for line in VALID.splitlines()
    ]
    with pytest.raises(SettingsError, match=key):
        load_settings(write(tmp_path, "\n".join(lines)))


def test_S1_AC3_unknown_key_is_rejected(tmp_path):
    with pytest.raises(SettingsError, match="clock_secondz"):
        load_settings(write(tmp_path, VALID + "clock_secondz = 1\n"))


def test_S1_AC3_missing_file_is_a_clear_error(tmp_path):
    with pytest.raises(SettingsError, match="settings.toml"):
        load_settings(tmp_path / "settings.toml")


def test_S1_AC1_shipped_settings_file_is_valid():
    root = Path(__file__).resolve().parents[1]
    s = load_settings(root / "settings.toml")
    assert s.clock_seconds == 120
    assert s.expert_window_size == 6


# --- Boundaries and messages (found by mutation testing) -------------------


def replace_line(key: str, value: int) -> str:
    return "\n".join(
        f"{key} = {value}" if line.startswith(f"{key} =") else line
        for line in VALID.splitlines()
    )


@pytest.mark.parametrize(
    "key,value",
    [
        ("clock_seconds", 1),
        ("expert_multiplier", 1),
        ("expert_window_size", 1),
        ("expert_window_size", 26),
        ("hit_margin_novice", 0),
        ("hit_margin_expert", 0),
        ("base_score", 0),
        ("hint_cost", 0),
    ],
)
def test_S1_AC3_the_lowest_and_highest_allowed_values_are_accepted(tmp_path, key, value):
    s = load_settings(write(tmp_path, replace_line(key, value)))
    assert getattr(s, key) == value


def test_S1_AC3_the_message_for_a_value_with_no_upper_limit_says_so(tmp_path):
    with pytest.raises(SettingsError, match=r"clock_seconds.*>= 1.*got 0"):
        load_settings(write(tmp_path, replace_line("clock_seconds", 0)))


def test_S1_AC3_the_message_for_a_value_with_an_upper_limit_gives_the_range(tmp_path):
    with pytest.raises(SettingsError, match=r"expert_window_size.*between 1 and 26.*got 27"):
        load_settings(write(tmp_path, replace_line("expert_window_size", 27)))


def test_S1_AC3_a_file_that_is_not_toml_is_a_clear_error(tmp_path):
    with pytest.raises(SettingsError, match=r"settings.toml.*not valid TOML"):
        load_settings(write(tmp_path, "this is = = not toml"))
