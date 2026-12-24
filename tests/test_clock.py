"""U3 clock. Seam: Game(..., clock=, started_at=), seconds_left, check_time(), guess()."""
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from hitwit.game import Game, GuessVerdict, Level, Result
from hitwit.settings import load_settings
from hitwit.words import Entry
from helpers import FakeClock

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = load_settings(ROOT / "settings.toml")  # clock_seconds = 120


def new_game(answer="Chess", level=Level.NOVICE, clock=None, **kwargs):
    clock = clock or FakeClock()
    entry = Entry(answer=answer, hints=("h1", "h2"))
    return Game(entry, level, SETTINGS, clock=clock, **kwargs), clock


def test_S6_AC1_clock_starts_at_the_setting():
    game, _ = new_game()
    assert game.seconds_left == 120


def test_S6_AC1_clock_counts_down_from_the_injected_time():
    game, clock = new_game()
    clock.advance(30)
    assert game.seconds_left == 90


def test_A1_seconds_left_is_rounded_down():
    game, clock = new_game()
    clock.advance(30.9)  # 89.1 seconds remain
    assert game.seconds_left == 89


def test_S6_AC2_seconds_left_never_goes_below_zero():
    game, clock = new_game()
    clock.advance(10_000)
    assert game.seconds_left == 0


def test_S6_AC2_a_clock_that_runs_backwards_never_gives_more_than_the_limit():
    game, clock = new_game()
    clock.advance(-50)
    assert game.seconds_left == 120


def test_S6_AC5_reading_the_clock_does_not_change_it():
    game, clock = new_game()
    clock.advance(10)
    assert [game.seconds_left for _ in range(3)] == [110, 110, 110]


def test_S6_AC1_clock_length_comes_from_settings():
    from dataclasses import replace

    clock = FakeClock()
    game = Game(
        Entry("Chess", ("a", "b")), Level.NOVICE, replace(SETTINGS, clock_seconds=10), clock=clock
    )
    clock.advance(4)
    assert game.seconds_left == 6


# --- Time Over -------------------------------------------------------------


def test_S5_AC4_check_time_ends_the_game_when_the_clock_reaches_zero():
    game, clock = new_game()
    clock.advance(120)
    game.check_time()
    assert game.result is Result.TIME_OVER


def test_S5_AC4_check_time_does_nothing_while_time_remains():
    game, clock = new_game()
    clock.advance(118)  # 2 seconds left
    game.check_time()
    assert game.result is None


def test_A3_the_game_ends_when_the_display_shows_zero():
    game, clock = new_game()
    clock.advance(119.5)  # 0.5 seconds remain: the clock shows 0
    game.check_time()
    assert game.seconds_left == 0
    assert game.result is Result.TIME_OVER


def test_S6_AC3_a_guess_at_zero_seconds_is_rejected_and_costs_nothing():
    game, clock = new_game()
    start_hits = game.hits_left
    clock.advance(120)
    assert game.guess("c") is GuessVerdict.GAME_OVER
    assert game.result is Result.TIME_OVER
    assert game.hits_left == start_hits
    assert game.guessed == frozenset()


def test_S6_AC3_a_guess_with_one_second_left_is_accepted():
    game, clock = new_game()
    clock.advance(119)
    assert game.guess("c") is GuessVerdict.CORRECT
    assert game.result is None


def test_S5_AC6_time_over_does_not_change_once_set():
    game, clock = new_game()
    clock.advance(500)
    game.check_time()
    clock.advance(500)
    game.check_time()
    assert game.result is Result.TIME_OVER
    assert game.seconds_left == 0


def test_S5_AC6_a_solved_game_never_becomes_time_over():
    game, clock = new_game("Ab")
    clock.advance(10)
    game.guess("a")
    game.guess("b")
    clock.advance(1_000)
    game.check_time()
    assert game.result is Result.SOLVED


def test_S5_AC6_a_hits_over_game_never_becomes_time_over():
    game, clock = new_game("Ab", Level.EXPERT)
    for letter in "xyzqw":
        game.guess(letter)
    clock.advance(1_000)
    game.check_time()
    assert game.result is Result.HITS_OVER


def test_S6_AC1_the_clock_stops_when_the_game_ends():
    game, clock = new_game("Ab")
    clock.advance(25)
    game.guess("a")
    game.guess("b")
    clock.advance(40)
    assert game.seconds_left == 95  # frozen at the moment it was solved


# --- Restoring a game after a refresh --------------------------------------


def test_S6_AC4_started_at_sets_the_start_time():
    clock = FakeClock(now=2_000.0)
    game, _ = new_game(clock=clock, started_at=1_950.0)
    assert game.seconds_left == 70


def test_S6_AC4_rebuilding_from_the_same_start_time_gives_the_same_seconds_left():
    clock = FakeClock(now=500.0)
    first, _ = new_game(clock=clock)
    clock.advance(33)
    rebuilt, _ = new_game(clock=clock, started_at=500.0)
    assert rebuilt.seconds_left == first.seconds_left == 87


@given(elapsed=st.floats(min_value=-1_000, max_value=10_000, allow_nan=False))
def test_seconds_left_is_always_a_whole_number_between_zero_and_the_limit(elapsed):
    game, clock = new_game()
    clock.advance(elapsed)
    assert isinstance(game.seconds_left, int)
    assert 0 <= game.seconds_left <= SETTINGS.clock_seconds


def test_S14_AC1_the_answer_is_given_when_time_runs_out():
    game, clock = new_game("Ab")
    assert game.answer is None
    clock.advance(500)
    game.check_time()
    assert game.result is Result.TIME_OVER
    assert game.answer == "Ab"
