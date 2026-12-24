"""Game settings, loaded from one TOML file (S1). No Streamlit imports."""
from __future__ import annotations

import string
import tomllib
from dataclasses import dataclass, fields
from pathlib import Path


class SettingsError(ValueError):
    """The settings file is missing or invalid."""


@dataclass(frozen=True)
class Settings:
    clock_seconds: int
    hit_margin_novice: int
    hit_margin_expert: int
    base_score: int
    points_per_hit_left: int
    points_per_second_left: int
    hint_cost: int
    expert_multiplier: int
    expert_window_size: int


# (minimum, maximum) allowed for each setting. None means no upper limit.
_LIMITS: dict[str, tuple[int, int | None]] = {
    "clock_seconds": (1, None),
    "hit_margin_novice": (0, None),
    "hit_margin_expert": (0, None),
    "base_score": (0, None),
    "points_per_hit_left": (0, None),
    "points_per_second_left": (0, None),
    "hint_cost": (0, None),
    "expert_multiplier": (1, None),
    "expert_window_size": (1, len(string.ascii_uppercase)),
}


def load_settings(path: Path) -> Settings:
    path = Path(path)
    try:
        raw = tomllib.loads(path.read_text())
    except FileNotFoundError:
        raise SettingsError(f"Settings file not found: {path}") from None
    except tomllib.TOMLDecodeError as err:
        raise SettingsError(f"Settings file {path} is not valid TOML: {err}") from None

    known = {f.name for f in fields(Settings)}
    for key in raw:
        if key not in known:
            raise SettingsError(f"Unknown setting '{key}' in {path}")

    values: dict[str, int] = {}
    for key in known:
        if key not in raw:
            raise SettingsError(f"Missing setting '{key}' in {path}")
        value = raw[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise SettingsError(f"Setting '{key}' must be a whole number, got {value!r}")
        low, high = _LIMITS[key]
        if value < low or (high is not None and value > high):
            limit = f">= {low}" if high is None else f"between {low} and {high}"
            raise SettingsError(f"Setting '{key}' must be {limit}, got {value}")
        values[key] = value
    return Settings(**values)
