"""Game core (U2): blocks, guesses, hits, counters, results. No Streamlit imports."""
from __future__ import annotations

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


class GuessOutcome(Enum):
    CORRECT = "correct"
    MISS = "miss"
    INVALID = "invalid"
    ALREADY_GUESSED = "already_guessed"
    GAME_OVER = "game_over"


def _is_letter(ch: str) -> bool:
    """True for one ASCII letter A-Z or a-z. Accented and wide letters do not count."""
    return len(ch) == 1 and ch.isascii() and ch.isalpha()


class Game:
    def __init__(self, entry: Entry, level: Level, settings: Settings) -> None:
        self._entry = entry
        self._level = level
        self._letters = frozenset(ch.upper() for ch in entry.answer if _is_letter(ch))
        margin = (
            settings.hit_margin_novice
            if level is Level.NOVICE
            else settings.hit_margin_expert
        )
        letter_count = sum(1 for ch in entry.answer if _is_letter(ch))
        self._hits_left = letter_count + margin
        self._guessed: frozenset[str] = frozenset()
        self._correct = 0
        self._miss = 0
        self._result: Result | None = None

    def guess(self, letter: str) -> GuessOutcome:
        if self._result is not None:
            return GuessOutcome.GAME_OVER
        if not _is_letter(letter):
            return GuessOutcome.INVALID
        letter = letter.upper()
        if letter in self._guessed:
            return GuessOutcome.ALREADY_GUESSED
        self._guessed = self._guessed | {letter}
        self._hits_left -= 1
        if letter in self._letters:
            self._correct += 1
            outcome = GuessOutcome.CORRECT
        else:
            self._miss += 1
            outcome = GuessOutcome.MISS
        self._update_result()
        return outcome

    def _update_result(self) -> None:
        # Solving wins even when the guess used the last hit.
        if self._letters <= self._guessed:
            self._result = Result.SOLVED
        elif self._hits_left == 0:
            self._result = Result.HITS_OVER

    @property
    def blocks(self) -> tuple[Block, ...]:
        return tuple(
            Block(char=ch, revealed=(not _is_letter(ch)) or ch.upper() in self._guessed)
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
