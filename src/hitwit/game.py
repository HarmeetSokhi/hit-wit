"""Game core (U2): blocks, guesses, hits, counters, results. No Streamlit imports."""
from __future__ import annotations

import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from hitwit.settings import Settings
from hitwit.words import Entry


class Level(Enum):
    NOVICE = "novice"
    EXPERT = "expert"


@dataclass(frozen=True)
class Block:
    char: str
    revealed: bool


class Result(Enum):
    SOLVED = "solved"
    HITS_OVER = "hits_over"
    TIME_OVER = "time_over"


class GuessVerdict(Enum):
    CORRECT = "correct"
    MISS = "miss"
    INVALID = "invalid"
    ALREADY_GUESSED = "already_guessed"
    GAME_OVER = "game_over"


def is_letter(ch: str) -> bool:
    """True for one ASCII letter A-Z or a-z. Accented and wide letters do not count."""
    return len(ch) == 1 and ch.isascii() and ch.isalpha()


class Game:
    def __init__(
        self,
        entry: Entry,
        level: Level,
        settings: Settings,
        clock: Callable[[], float] = time.time,
        started_at: float | None = None,
    ) -> None:
        self._entry = entry
        self._level = level
        self._settings = settings
        self._clock = clock
        # Passing started_at lets the UI rebuild a game after a browser refresh.
        self._started_at = clock() if started_at is None else started_at
        self._seconds_left_at_end: int | None = None
        self._hints_shown: tuple[str, ...] = ()
        self._letters = frozenset(ch.upper() for ch in entry.answer if is_letter(ch))
        margin = (
            settings.hit_margin_novice
            if level is Level.NOVICE
            else settings.hit_margin_expert
        )
        # One hit for each different letter, plus a margin: a perfect game always ends with the
        # margin left, whatever the word (ADR 0003).
        self._hits_left = len(self._letters) + margin
        self._guessed: frozenset[str] = frozenset()
        self._correct = 0
        self._miss = 0
        self._result: Result | None = None

    def check_time(self) -> None:
        """End the game as Time Over if the clock has reached zero."""
        if self._result is None and self._live_seconds_left() == 0:
            self._finish(Result.TIME_OVER)

    def guess(self, letter: str) -> GuessVerdict:
        self.check_time()
        if self._result is not None:
            return GuessVerdict.GAME_OVER
        if not is_letter(letter):
            return GuessVerdict.INVALID
        letter = letter.upper()
        if letter in self._guessed:
            return GuessVerdict.ALREADY_GUESSED
        self._guessed = self._guessed | {letter}
        self._hits_left -= 1
        if letter in self._letters:
            self._correct += 1
            verdict = GuessVerdict.CORRECT
        else:
            self._miss += 1
            verdict = GuessVerdict.MISS
        self._update_result()
        return verdict

    def _update_result(self) -> None:
        # Solving wins even when the guess used the last hit.
        if self._letters <= self._guessed:
            self._finish(Result.SOLVED)
        elif self._hits_left == 0:
            self._finish(Result.HITS_OVER)

    def _finish(self, result: Result) -> None:
        # The clock stops at the moment the game ends.
        self._seconds_left_at_end = self._live_seconds_left()
        self._result = result

    def _live_seconds_left(self) -> int:
        remaining = self._settings.clock_seconds - (self._clock() - self._started_at)
        return max(0, min(self._settings.clock_seconds, math.floor(remaining)))

    def use_hint(self) -> str | None:
        """Show the next hint. Returns None when none is left or the game has ended."""
        self.check_time()
        if self._result is not None or self.hints_used >= len(self._entry.hints):
            return None
        hint = self._entry.hints[self.hints_used]
        self._hints_shown = self._hints_shown + (hint,)
        return hint

    @property
    def hints_shown(self) -> tuple[str, ...]:
        return self._hints_shown

    @property
    def hints_used(self) -> int:
        return len(self._hints_shown)

    @property
    def hints_left(self) -> int:
        return len(self._entry.hints) - self.hints_used

    @property
    def score(self) -> int | None:
        """None while playing. 0 unless Solved. Fixed at the moment the game ends."""
        if self._result is None:
            return None
        if self._result is not Result.SOLVED:
            return 0
        s = self._settings
        points = (
            s.base_score
            + s.points_per_hit_left * self._hits_left
            + s.points_per_second_left * self.seconds_left
            - s.hint_cost * self.hints_used
        )
        multiplier = s.expert_multiplier if self._level is Level.EXPERT else 1
        return max(0, points) * multiplier

    @property
    def max_score(self) -> int:
        """The highest score this level allows: no misses, no hints and no time used."""
        s = self._settings
        margin = s.hit_margin_novice if self._level is Level.NOVICE else s.hit_margin_expert
        points = (
            s.base_score
            + s.points_per_hit_left * margin
            + s.points_per_second_left * s.clock_seconds
        )
        multiplier = s.expert_multiplier if self._level is Level.EXPERT else 1
        return points * multiplier

    @property
    def seconds_left(self) -> int:
        if self._seconds_left_at_end is not None:
            return self._seconds_left_at_end
        return self._live_seconds_left()

    @property
    def blocks(self) -> tuple[Block, ...]:
        return tuple(
            Block(char=ch, revealed=(not is_letter(ch)) or ch.upper() in self._guessed)
            for ch in self._entry.answer
        )

    @property
    def hits_left(self) -> int:
        return self._hits_left

    @property
    def correct(self) -> int:
        return self._correct

    @property
    def miss(self) -> int:
        return self._miss

    @property
    def guessed(self) -> frozenset[str]:
        return self._guessed

    @property
    def result(self) -> Result | None:
        return self._result

    @property
    def answer(self) -> str | None:
        """The full answer, given only once the game has ended."""
        return self._entry.answer if self._result is not None else None
