"""U7 game session. Seam: GameSession(settings, topics, clock, rng).new_game(topic_key, level)."""
import random
from pathlib import Path

import pytest
from helpers import FakeClock

from hitwit.game import Level
from hitwit.session import GameSession
from hitwit.settings import load_settings
from hitwit.words import Entry, Topic

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = load_settings(ROOT / "settings.toml")


def topic(name: str, answers: list[str]) -> Topic:
    return Topic(name, tuple(Entry(a, ("h1", "h2")) for a in answers))


TOPICS = {
    "cricket": topic("Cricket", ["Wicket", "Yorker", "Googly", "Bouncer"]),
    "science": topic("Science", ["Atom", "Magnet", "Galaxy"]),
    "single": topic("Single", ["Only"]),
}


def new_session(seed=1, clock=None) -> GameSession:
    return GameSession(SETTINGS, TOPICS, clock=clock or FakeClock(), rng=random.Random(seed))


def answer_of(game) -> str:
    """Read the answer by finishing the game: guess every letter."""
    for letter in "abcdefghijklmnopqrstuvwxyz":
        game.guess(letter)
        if game.result is not None:
            break
    return game.answer


def test_S14_AC2_a_new_game_starts_for_the_chosen_topic_and_level():
    session = new_session()
    novice = session.new_game("cricket", Level.NOVICE)
    expert = session.new_game("science", Level.EXPERT)
    assert novice.result is None and expert.result is None
    assert all(not b.revealed for b in novice.blocks if b.char.isalpha())
    assert (novice.correct, novice.miss, expert.correct, expert.miss) == (0, 0, 0, 0)


def test_S11_AC4_the_level_sets_the_hit_limit():
    session = new_session()
    novice = session.new_game("single", Level.NOVICE)  # "Only": 4 letters
    expert = session.new_game("single", Level.EXPERT)
    assert novice.hits_left == 4 + SETTINGS.hit_margin_novice
    assert expert.hits_left == 4 + SETTINGS.hit_margin_expert


def test_S14_AC2_play_again_gives_every_answer_once_before_any_repeat():
    session = new_session(seed=7)
    answers = [answer_of(session.new_game("cricket", Level.NOVICE)) for _ in range(4)]
    assert sorted(answers) == sorted(e.answer for e in TOPICS["cricket"].entries)


def test_S14_AC2_play_again_never_repeats_the_answer_just_played():
    for seed in range(40):
        session = new_session(seed=seed)
        answers = [answer_of(session.new_game("science", Level.NOVICE)) for _ in range(9)]
        assert all(a != b for a, b in zip(answers, answers[1:])), (seed, answers)


def test_S14_AC2_the_deck_carries_on_when_the_level_changes():
    session = new_session(seed=3)
    first = answer_of(session.new_game("cricket", Level.NOVICE))
    second = answer_of(session.new_game("cricket", Level.EXPERT))
    assert first != second


def test_S2_AC3_each_topic_has_its_own_deck():
    session = new_session(seed=5)
    cricket_first = answer_of(session.new_game("cricket", Level.NOVICE))
    science = [answer_of(session.new_game("science", Level.NOVICE)) for _ in range(3)]
    assert sorted(science) == sorted(e.answer for e in TOPICS["science"].entries)
    # Cricket's deck was not used up by the science games.
    rest = [answer_of(session.new_game("cricket", Level.NOVICE)) for _ in range(3)]
    assert sorted([cricket_first, *rest]) == sorted(e.answer for e in TOPICS["cricket"].entries)


def test_S2_AC5_a_topic_with_one_answer_gives_it_every_time():
    session = new_session()
    answers = [answer_of(session.new_game("single", Level.NOVICE)) for _ in range(3)]
    assert answers == ["Only"] * 3


def test_S6_AC1_games_use_the_clock_the_session_was_given():
    clock = FakeClock()
    session = new_session(clock=clock)
    game = session.new_game("cricket", Level.NOVICE)
    clock.advance(30)
    assert game.seconds_left == SETTINGS.clock_seconds - 30


def test_S6_AC1_each_new_game_starts_its_own_clock():
    clock = FakeClock()
    session = new_session(clock=clock)
    first = session.new_game("cricket", Level.NOVICE)
    clock.advance(50)
    second = session.new_game("cricket", Level.NOVICE)
    assert first.seconds_left == SETTINGS.clock_seconds - 50
    assert second.seconds_left == SETTINGS.clock_seconds


def test_S11_an_unknown_topic_is_refused_and_names_the_key():
    with pytest.raises(ValueError, match="nonsense"):
        new_session().new_game("nonsense", Level.NOVICE)


def test_S11_the_same_seed_gives_the_same_games():
    a = new_session(seed=11)
    b = new_session(seed=11)
    run_a = [answer_of(a.new_game("cricket", Level.NOVICE)) for _ in range(6)]
    run_b = [answer_of(b.new_game("cricket", Level.NOVICE)) for _ in range(6)]
    assert run_a == run_b


# --- Best score this visit (S14-AC7 to AC10) -------------------------------

from hitwit.game import Result  # noqa: E402


def play(session, topic_key, level, clock, *, hint=False, win=True, wait=0):
    """Play one game on the 'single' answer 'Only' (4 different letters) and return it."""
    game = session.new_game(topic_key, level)
    if hint:
        game.use_hint()
    clock.advance(wait)
    letters = "only" if win else "xzqjwvkbfghd"  # none of these is in "Only"
    for letter in letters:
        game.guess(letter)
        if game.result is not None:
            break
    return game


def solved_session():
    clock = FakeClock()
    return new_session(clock=clock), clock


def test_S14_AC7_there_is_no_best_before_a_game_has_been_solved():
    session, _ = solved_session()
    assert session.best("single", Level.NOVICE) is None


def test_S14_AC8_the_first_solved_game_is_a_new_best():
    session, clock = solved_session()
    game = play(session, "single", Level.NOVICE, clock)
    assert game.result is Result.SOLVED
    assert session.record(game) is True
    assert session.best("single", Level.NOVICE) == game.score == 2000


def test_S14_AC8_a_higher_score_beats_the_best_and_a_lower_one_does_not():
    session, clock = solved_session()
    first = play(session, "single", Level.NOVICE, clock, hint=True)  # 1900
    assert session.record(first) is True
    lower = play(session, "single", Level.NOVICE, clock, hint=True, wait=10)  # 1800
    assert session.record(lower) is False
    assert session.best("single", Level.NOVICE) == 1900
    higher = play(session, "single", Level.NOVICE, clock)  # 2000
    assert session.record(higher) is True
    assert session.best("single", Level.NOVICE) == 2000


def test_S14_AC8_an_equal_score_is_not_a_new_best():
    session, clock = solved_session()
    assert session.record(play(session, "single", Level.NOVICE, clock)) is True
    assert session.record(play(session, "single", Level.NOVICE, clock)) is False


def test_S14_AC9_a_game_that_is_not_solved_never_becomes_a_best():
    session, clock = solved_session()
    lost = play(session, "single", Level.EXPERT, clock, win=False)
    assert lost.result is Result.HITS_OVER
    assert session.record(lost) is False
    assert session.best("single", Level.EXPERT) is None


def test_S14_AC9_a_loss_does_not_lower_an_existing_best():
    session, clock = solved_session()
    session.record(play(session, "single", Level.NOVICE, clock))
    lost = play(session, "single", Level.NOVICE, clock, win=False)
    assert session.record(lost) is False
    assert session.best("single", Level.NOVICE) == 2000


def test_S14_AC9_time_over_is_not_a_best_either():
    session, clock = solved_session()
    game = session.new_game("single", Level.NOVICE)
    clock.advance(500)
    game.check_time()
    assert game.result is Result.TIME_OVER
    assert session.record(game) is False
    assert session.best("single", Level.NOVICE) is None


def test_S14_AC10_each_topic_and_level_has_its_own_best():
    session, clock = solved_session()
    session.record(play(session, "single", Level.NOVICE, clock))
    assert session.best("single", Level.EXPERT) is None
    assert session.best("cricket", Level.NOVICE) is None
    assert session.record(play(session, "single", Level.EXPERT, clock)) is True
    assert session.best("single", Level.EXPERT) == 3700
    assert session.best("single", Level.NOVICE) == 2000


def test_S14_AC8_recording_the_same_game_twice_gives_the_same_answer():
    session, clock = solved_session()
    game = play(session, "single", Level.NOVICE, clock)
    assert session.record(game) is True
    assert session.record(game) is True  # a repeat does not turn "new best" into "not new"
    assert session.best("single", Level.NOVICE) == 2000


def test_S14_a_game_still_running_cannot_be_recorded():
    session, _ = solved_session()
    game = session.new_game("single", Level.NOVICE)
    with pytest.raises(ValueError, match="still running"):
        session.record(game)


def test_S14_a_game_from_another_session_cannot_be_recorded():
    one, clock = solved_session()
    other = new_session(clock=clock)
    game = play(other, "single", Level.NOVICE, clock)
    with pytest.raises(ValueError, match="not started by this session"):
        one.record(game)
