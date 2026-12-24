"""U4 hints. Seam: Game.use_hint(), hints_shown, hints_used, score."""
from dataclasses import replace
from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

from hitwit.game import Game, Level, Result
from hitwit.settings import load_settings
from hitwit.words import Entry
from helpers import FakeClock

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = load_settings(ROOT / "settings.toml")


def new_game(answer="Ab", level=Level.NOVICE, settings=SETTINGS):
    clock = FakeClock()
    entry = Entry(answer, ("first clue", "second clue"))
    return Game(entry, level, settings, clock=clock), clock


# --- Slice 1: using hints --------------------------------------------------


def test_S8_AC1_first_request_gives_hint_one_then_hint_two():
    game, _ = new_game()
    assert game.use_hint() == "first clue"
    assert game.use_hint() == "second clue"


def test_S8_AC2_a_third_request_gives_nothing_and_costs_nothing():
    game, _ = new_game()
    game.use_hint()
    game.use_hint()
    assert game.use_hint() is None
    assert game.hints_used == 2


def test_S8_AC3_hints_used_counts_the_hints_shown():
    game, _ = new_game()
    assert game.hints_used == 0
    game.use_hint()
    assert game.hints_used == 1
    game.use_hint()
    assert game.hints_used == 2


def test_S8_AC4_shown_hints_stay_available_in_order():
    game, _ = new_game()
    assert game.hints_shown == ()
    game.use_hint()
    assert game.hints_shown == ("first clue",)
    game.use_hint()
    game.use_hint()
    assert game.hints_shown == ("first clue", "second clue")


def test_S8_a_hint_costs_no_hit_and_no_time():
    game, clock = new_game()
    hits, seconds = game.hits_left, game.seconds_left
    game.use_hint()
    assert (game.hits_left, game.seconds_left) == (hits, seconds)
    assert (game.correct, game.miss, game.guessed) == (0, 0, frozenset())


def test_S8_AC5_no_hint_after_the_game_is_solved():
    game, _ = new_game()
    game.guess("a")
    game.guess("b")
    assert game.use_hint() is None
    assert game.hints_used == 0


def test_S8_AC5_no_hint_after_hits_over():
    game, _ = new_game(level=Level.EXPERT)
    for letter in "xyzqw":
        game.guess(letter)
    assert game.result is Result.HITS_OVER
    assert game.use_hint() is None
    assert game.hints_used == 0


def test_S8_AC5_a_hint_request_at_zero_seconds_ends_the_game_and_gives_nothing():
    game, clock = new_game()
    clock.advance(120)
    assert game.use_hint() is None
    assert game.result is Result.TIME_OVER
    assert game.hints_used == 0


def test_S8_AC4_hints_already_shown_remain_after_the_game_ends():
    game, _ = new_game()
    game.use_hint()
    game.guess("a")
    game.guess("b")
    assert game.hints_shown == ("first clue",)


# --- Slice 2: hint cost in the score (cases deferred from U3) --------------


def finish_with(game: Game, clock: FakeClock, misses: str, elapsed: float) -> None:
    for letter in misses:
        game.guess(letter)
    clock.advance(elapsed)
    game.guess("a")
    game.guess("b")


def test_S7_AC1_worked_example_with_one_hint_novice():
    # "Ab": 8 hits. Two misses plus a and b leave 4. 60 s elapsed leaves 60 s.
    game, clock = new_game(level=Level.NOVICE)
    game.use_hint()
    finish_with(game, clock, "xy", elapsed=60)
    assert (game.hits_left, game.seconds_left, game.hints_used) == (4, 60, 1)
    assert game.score == 500 + 4 * 50 + 60 * 10 - 1 * 100 == 1200


def test_S7_AC2_same_game_on_expert_is_doubled():
    # "Ab": 5 hits. One miss plus a and b leave 2. 60 s elapsed leaves 60 s.
    game, clock = new_game(level=Level.EXPERT)
    game.use_hint()
    finish_with(game, clock, "x", elapsed=60)
    assert (game.hits_left, game.seconds_left, game.hints_used) == (2, 60, 1)
    assert game.score == (500 + 2 * 50 + 60 * 10 - 100) * 2 == 2200


def test_S7_AC5_last_hit_last_second_two_hints():
    # The story said "0 seconds left", but a game at 0 seconds is Time Over.
    # The lowest solved state is 1 second left: 500 + 0 + 10 - 200 = 310.
    game, clock = new_game(level=Level.NOVICE)
    game.use_hint()
    game.use_hint()
    finish_with(game, clock, "xyzqwv", elapsed=119)
    assert (game.hits_left, game.seconds_left, game.hints_used) == (0, 1, 2)
    assert game.result is Result.SOLVED
    assert game.score == 310


def test_S7_AC4_the_score_never_goes_below_zero():
    harsh = replace(SETTINGS, hint_cost=5_000)
    game, clock = new_game(settings=harsh)
    game.use_hint()
    game.use_hint()
    finish_with(game, clock, "", elapsed=119)
    assert game.result is Result.SOLVED
    assert game.score == 0


def test_S7_AC4_the_floor_applies_before_the_expert_multiplier():
    harsh = replace(SETTINGS, hint_cost=5_000)
    game, clock = new_game(level=Level.EXPERT, settings=harsh)
    game.use_hint()
    finish_with(game, clock, "", elapsed=119)
    assert game.score == 0


def test_S7_hint_cost_comes_from_settings():
    cheap = replace(SETTINGS, hint_cost=1)
    game, clock = new_game(settings=cheap)
    game.use_hint()
    finish_with(game, clock, "", elapsed=20)  # 6 hits left, 100 s left
    assert game.score == 500 + 6 * 50 + 100 * 10 - 1 == 1799


def test_S7_a_late_hint_request_does_not_change_a_finished_score():
    game, clock = new_game()
    finish_with(game, clock, "", elapsed=20)
    before = game.score
    game.use_hint()
    assert game.score == before == 1800


@given(first=st.integers(0, 2), second=st.integers(0, 2))
def test_S7_each_extra_hint_never_raises_the_score(first, second):
    low, high = sorted((first, second))
    scores = []
    for hints in (low, high):
        game, clock = new_game()
        for _ in range(hints):
            game.use_hint()
        finish_with(game, clock, "", elapsed=30)
        scores.append(game.score)
    assert scores[1] <= scores[0]


# --- hints_left, for the hint button on the game screen --------------------


def test_S8_AC2_hints_left_counts_down_from_the_hints_the_answer_has():
    game, _ = new_game()
    assert game.hints_left == 2
    game.use_hint()
    assert game.hints_left == 1
    game.use_hint()
    assert game.hints_left == 0
    game.use_hint()
    assert game.hints_left == 0
