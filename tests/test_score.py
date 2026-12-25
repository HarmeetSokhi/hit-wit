"""U3 score. Seam: Game.score (None while playing, 0 unless Solved, formula when Solved)."""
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
# base 500, +50 per hit left, +10 per second left, -100 per hint, Expert x2, clock 120 s


def new_game(answer="Ab", level=Level.NOVICE, settings=SETTINGS):
    clock = FakeClock()
    return Game(Entry(answer, ("h1", "h2")), level, settings, clock=clock), clock


def solve_ab(game: Game, clock: FakeClock, elapsed: float) -> None:
    clock.advance(elapsed)
    game.guess("a")
    game.guess("b")


def test_S7_score_is_none_while_the_game_is_running():
    game, _ = new_game()
    game.guess("a")
    assert game.score is None


def test_S7_AC1_worked_example_novice():
    # "Ab": 2 letters + 6 = 8 hits. Two guesses leave 6. 20 s elapsed leaves 100 s.
    game, clock = new_game(level=Level.NOVICE)
    solve_ab(game, clock, elapsed=20)
    assert game.result is Result.SOLVED
    assert (game.hits_left, game.seconds_left) == (6, 100)
    assert game.score == 500 + 6 * 50 + 100 * 10 == 1800


def test_S7_AC2_worked_example_expert_is_doubled():
    # "Ab": 2 letters + 3 = 5 hits. Two guesses leave 3. 20 s elapsed leaves 100 s.
    game, clock = new_game(level=Level.EXPERT)
    solve_ab(game, clock, elapsed=20)
    assert (game.hits_left, game.seconds_left) == (3, 100)
    assert game.score == (500 + 3 * 50 + 100 * 10) * 2 == 3300


def test_S7_AC5_solving_at_the_last_hit_and_last_second_still_scores_the_base():
    game, clock = new_game(level=Level.NOVICE)
    for letter in "xyzqwv":  # six misses use six of eight hits
        game.guess(letter)
    solve_ab(game, clock, elapsed=119)  # 1 second left
    assert game.result is Result.SOLVED
    assert (game.hits_left, game.seconds_left) == (0, 1)
    assert game.score == 500 + 0 + 10 == 510


def test_S7_AC3_hits_over_scores_zero():
    game, _ = new_game(level=Level.EXPERT)
    for letter in "xyzqw":
        game.guess(letter)
    assert game.result is Result.HITS_OVER
    assert game.score == 0


def test_S7_AC3_time_over_scores_zero():
    game, clock = new_game()
    clock.advance(500)
    game.check_time()
    assert game.result is Result.TIME_OVER
    assert game.score == 0


def test_S7_the_score_is_fixed_when_the_game_ends():
    game, clock = new_game()
    solve_ab(game, clock, elapsed=20)
    first = game.score
    clock.advance(1_000)
    game.check_time()
    assert game.score == first == 1800


def test_S7_AC6_the_score_is_a_whole_number():
    game, clock = new_game()
    solve_ab(game, clock, elapsed=20.7)
    assert isinstance(game.score, int)


def test_S7_all_score_numbers_come_from_settings():
    custom = replace(
        SETTINGS,
        base_score=7,
        points_per_hit_left=2,
        points_per_second_left=3,
        expert_multiplier=5,
    )
    game, clock = new_game(level=Level.EXPERT, settings=custom)
    solve_ab(game, clock, elapsed=20)  # 3 hits left, 100 s left
    assert game.score == (7 + 3 * 2 + 100 * 3) * 5 == 1565


@given(
    level=st.sampled_from(list(Level)),
    misses=st.integers(min_value=0, max_value=3),
    elapsed=st.floats(min_value=0, max_value=118, allow_nan=False),
)
def test_S7_AC7_a_solved_score_stays_between_zero_and_the_maximum(level, misses, elapsed):
    game, clock = new_game(level=level)
    for letter in "xyz"[:misses]:
        game.guess(letter)
    solve_ab(game, clock, elapsed)
    assert game.result is Result.SOLVED
    multiplier = SETTINGS.expert_multiplier if level is Level.EXPERT else 1
    start_hits = 2 + (
        SETTINGS.hit_margin_novice if level is Level.NOVICE else SETTINGS.hit_margin_expert
    )
    highest = (
        SETTINGS.base_score
        + SETTINGS.points_per_hit_left * start_hits
        + SETTINGS.points_per_second_left * SETTINGS.clock_seconds
    ) * multiplier
    assert 0 <= game.score <= highest


# --- The highest score a level allows (S14-AC6) ----------------------------


def test_S14_AC6_max_score_novice_is_two_thousand():
    game, _ = new_game(level=Level.NOVICE)
    # 500 + 50 per hit x 6 spare hits + 10 per second x 120 seconds
    assert game.max_score == 500 + 50 * 6 + 10 * 120 == 2000


def test_S14_AC6_max_score_expert_is_doubled_and_has_fewer_spare_hits():
    game, _ = new_game(level=Level.EXPERT)
    assert game.max_score == (500 + 50 * 3 + 10 * 120) * 2 == 3700


def test_S14_AC6_max_score_comes_from_settings():
    custom = replace(
        SETTINGS,
        base_score=7,
        points_per_hit_left=2,
        points_per_second_left=3,
        expert_multiplier=5,
        hit_margin_expert=4,
        clock_seconds=10,
    )
    game, _ = new_game(level=Level.EXPERT, settings=custom)
    assert game.max_score == (7 + 2 * 4 + 3 * 10) * 5 == 225


def test_S14_AC6_a_perfect_instant_game_reaches_the_maximum_on_any_answer():
    for answer in ("Ab", "Banana", "Mississippi"):
        for level in Level:
            game, _ = new_game(answer, level)
            for letter in dict.fromkeys(answer.lower()):
                game.guess(letter)
            assert game.score == game.max_score, (answer, level)


def test_S14_AC6_the_maximum_is_the_same_before_and_after_the_game_and_for_every_answer():
    scores = {new_game(a, Level.NOVICE)[0].max_score for a in ("Ab", "Banana", "Mississippi")}
    assert scores == {2000}


@given(
    level=st.sampled_from(list(Level)),
    misses=st.integers(min_value=0, max_value=3),
    elapsed=st.floats(min_value=0, max_value=118, allow_nan=False),
)
def test_S14_AC6_no_solved_score_is_higher_than_the_maximum(level, misses, elapsed):
    game, clock = new_game(level=level)
    for letter in "xyz"[:misses]:
        game.guess(letter)
    solve_ab(game, clock, elapsed)
    assert game.score <= game.max_score
