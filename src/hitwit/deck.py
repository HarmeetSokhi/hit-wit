"""Word deck: gives every entry once before any repeats (S2). No Streamlit imports."""
from __future__ import annotations

import random
from collections.abc import Sequence

from hitwit.words import Entry


class WordDeck:
    def __init__(self, entries: Sequence[Entry], rng: random.Random) -> None:
        if not entries:
            raise ValueError("A deck needs at least one entry")
        self._entries = list(entries)
        self._rng = rng
        self._pile: list[Entry] = []
        self._last: Entry | None = None

    def draw(self) -> Entry:
        if not self._pile:
            self._refill()
        self._last = self._pile.pop()
        return self._last

    def _refill(self) -> None:
        pile = self._entries[:]
        self._rng.shuffle(pile)
        # The next draw is pile[-1]. Avoid repeating the last drawn entry across cycles.
        if len(pile) > 1 and pile[-1] is self._last:
            pile[0], pile[-1] = pile[-1], pile[0]
        self._pile = pile
