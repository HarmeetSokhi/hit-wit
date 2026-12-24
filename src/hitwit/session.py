"""Game session (U7): starts games and remembers which answers each topic has used.

Pure Python with no Streamlit import (ADR 0002). One session lasts as long as one player's
browser session (ADR 0007: a refresh starts a new session).
"""
from __future__ import annotations

import random
import time
from collections.abc import Callable, Mapping

from hitwit.deck import WordDeck
from hitwit.game import Game, Level
from hitwit.settings import Settings
from hitwit.words import Topic


class GameSession:
    def __init__(
        self,
        settings: Settings,
        topics: Mapping[str, Topic],
        clock: Callable[[], float] = time.time,
        rng: random.Random | None = None,
    ) -> None:
        self._settings = settings
        self._topics = topics
        self._clock = clock
        self._rng = rng or random.Random()
        self._decks: dict[str, WordDeck] = {}

    def new_game(self, topic_key: str, level: Level) -> Game:
        """Start a game. Answers in a topic do not repeat until its list is used up."""
        if topic_key not in self._topics:
            raise ValueError(f"Unknown topic '{topic_key}'")
        if topic_key not in self._decks:
            self._decks[topic_key] = WordDeck(self._topics[topic_key].entries, self._rng)
        entry = self._decks[topic_key].draw()
        return Game(entry, level, self._settings, clock=self._clock)
