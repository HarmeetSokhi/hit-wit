"""Alphabet Box (U5): which letters the player can see and pick. No Streamlit imports.

Novice shows all 26 letters. Expert shows a small window that scrolls one letter at a time.
"""
from __future__ import annotations

import string
from collections.abc import Iterable
from dataclasses import dataclass

from hitwit.game import Level
from hitwit.settings import Settings

_ALPHABET = string.ascii_uppercase


@dataclass(frozen=True)
class Choice:
    letter: str
    guessed: bool


class AlphabetBox:
    def __init__(self, level: Level, settings: Settings) -> None:
        self._size = (
            len(_ALPHABET)
            if level is Level.NOVICE
            else min(settings.expert_window_size, len(_ALPHABET))
        )
        self._start = 0

    @property
    def _last_start(self) -> int:
        return len(_ALPHABET) - self._size

    @property
    def can_scroll_left(self) -> bool:
        return self._start > 0

    @property
    def can_scroll_right(self) -> bool:
        return self._start < self._last_start

    def scroll_left(self) -> None:
        if self.can_scroll_left:
            self._start -= 1

    def scroll_right(self) -> None:
        if self.can_scroll_right:
            self._start += 1

    def choices(self, guessed: Iterable[str]) -> tuple[Choice, ...]:
        marked = {letter.upper() for letter in guessed}
        window = _ALPHABET[self._start : self._start + self._size]
        return tuple(Choice(letter, letter in marked) for letter in window)
