"""Word data: one JSON file per topic (S2). No Streamlit imports.

File shape:
    {"topic": "Cricket", "entries": [{"answer": "Wicket", "hints": ["hint 1", "hint 2"]}]}
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

HINTS_PER_ENTRY = 2


class WordsError(ValueError):
    """A word data file is missing or invalid."""


@dataclass(frozen=True)
class Entry:
    answer: str
    hints: tuple[str, ...]


@dataclass(frozen=True)
class Topic:
    name: str
    entries: tuple[Entry, ...]


def _parse_entry(raw: object, where: str) -> Entry:
    if not isinstance(raw, dict):
        raise WordsError(f"{where}: must be an object with 'answer' and 'hints'")
    answer = raw.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        raise WordsError(f"{where}: 'answer' must be a non-empty string")
    if not any("A" <= ch <= "Z" for ch in answer.upper()):
        raise WordsError(f"{where}: 'answer' needs at least one letter A-Z")
    hints = raw.get("hints")
    if (
        not isinstance(hints, list)
        or len(hints) != HINTS_PER_ENTRY
        or not all(isinstance(h, str) and h.strip() for h in hints)
    ):
        raise WordsError(
            f"{where}: 'hints' must be a list of exactly {HINTS_PER_ENTRY} non-empty strings"
        )
    return Entry(answer=answer, hints=tuple(hints))


def load_topic(path: Path) -> Topic:
    path = Path(path)
    try:
        raw = json.loads(path.read_text())
    except FileNotFoundError:
        raise WordsError(f"Word file not found: {path.name}") from None
    except json.JSONDecodeError as err:
        raise WordsError(f"{path.name}: not valid JSON ({err})") from None

    if not isinstance(raw, dict):
        raise WordsError(f"{path.name}: top level must be an object")
    name = raw.get("topic")
    if not isinstance(name, str) or not name.strip():
        raise WordsError(f"{path.name}: 'topic' must be a non-empty string")
    entries = raw.get("entries")
    if not isinstance(entries, list) or not entries:
        raise WordsError(f"{path.name}: 'entries' must be a non-empty list")

    parsed = tuple(
        _parse_entry(item, f"{path.name}, entry {i}") for i, item in enumerate(entries, start=1)
    )
    return Topic(name=name, entries=parsed)


def load_all_topics(directory: Path) -> dict[str, Topic]:
    directory = Path(directory)
    return {p.stem: load_topic(p) for p in sorted(directory.glob("*.json"))}
