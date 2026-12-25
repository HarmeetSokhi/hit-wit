"""Game session (U7): starts games and remembers which answers each topic has used.

Pure Python with no Streamlit import (ADR 0002). One session lasts as long as one player's
browser session (ADR 0007: a refresh starts a new session).
"""
from __future__ import annotations

import random
import time
from collections.abc import Callable, Mapping

from hitwit.deck import WordDeck
from hitwit.game import Game, Level, Result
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
        self._best: dict[tuple[str, Level], int] = {}
        # Every game this session started, with where it was played, and what recording it said.
        self._started: dict[int, tuple[Game, str, Level]] = {}
        self._verdicts: dict[int, bool] = {}

    def new_game(self, topic_key: str, level: Level) -> Game:
        """Start a game. Answers in a topic do not repeat until its list is used up."""
        if topic_key not in self._topics:
            raise ValueError(f"Unknown topic '{topic_key}'")
        if topic_key not in self._decks:
            self._decks[topic_key] = WordDeck(self._topics[topic_key].entries, self._rng)
        entry = self._decks[topic_key].draw()
        game = Game(entry, level, self._settings, clock=self._clock)
        self._started[id(game)] = (game, topic_key, level)
        return game

    def best(self, topic_key: str, level: Level) -> int | None:
        """The highest solved score for this topic and level so far, or None."""
        return self._best.get((topic_key, level))

    def record(self, game: Game) -> bool:
        """Note a finished game. True if it is a new best (a solved game that beat the old best).

        Asking again about the same game gives the same answer, so a page can ask on every redraw.
        """
        if id(game) not in self._started or self._started[id(game)][0] is not game:
            raise ValueError("This game was not started by this session")
        if game.result is None:
            raise ValueError("This game is still running")
        if id(game) in self._verdicts:
            return self._verdicts[id(game)]
        _, topic_key, level = self._started[id(game)]
        previous = self._best.get((topic_key, level))
        is_best = game.result is Result.SOLVED and (previous is None or game.score > previous)
        if is_best:
            self._best[(topic_key, level)] = game.score
        self._verdicts[id(game)] = is_best
        return is_best
