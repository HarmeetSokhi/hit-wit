"""U2 game core. Seam: Game(entry, level, settings), guess(letter), read-only state."""
from pathlib import Path

import pytest

from hitwit.game import Game, Level
from hitwit.settings import load_settings
from hitwit.words import Entry

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = load_settings(ROOT / "settings.toml")


def entry(answer: str) -> Entry:
    return Entry(answer=answer, hints=("hint one", "hint two"))


def shown(game: Game) -> str:
    """The display as text: revealed characters, '_' for hidden letters."""
    return "".join(b.char if b.revealed else "_" for b in game.blocks)


# --- Slice 1: a new game ---------------------------------------------------


def test_S3_AC1_new_game_hides_every_letter_and_shows_other_characters():
    game = Game(entry("Mughal-E-Azam"), Level.EXPERT, SETTINGS)
    assert shown(game) == "______-_-____"


def test_S3_AC1_spaces_are_shown_from_the_start():
    game = Game(entry("Hit Wit"), Level.NOVICE, SETTINGS)
    assert shown(game) == "___ ___"


def test_S4_AC1_novice_hits_are_the_different_letters_plus_six():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)  # C, H, E, S: 4 different letters
    assert game.hits_left == 4 + 6


def test_S4_AC1_expert_hits_are_the_different_letters_plus_three():
    game = Game(entry("Chess"), Level.EXPERT, SETTINGS)
    assert game.hits_left == 4 + 3


def test_S4_AC4_repeated_letters_and_non_letters_add_nothing():
    game = Game(entry("Hit Wit"), Level.NOVICE, SETTINGS)  # H, I, T, W; a space and repeats
    assert game.hits_left == 4 + 6


def test_S4_AC1_hit_margin_comes_from_settings():
    from dataclasses import replace

    custom = replace(SETTINGS, hit_margin_novice=1)
    assert Game(entry("Chess"), Level.NOVICE, custom).hits_left == 4 + 1


def test_S4_AC6_a_repeated_letter_does_not_add_hits():
    assert (
        Game(entry("Banana"), Level.NOVICE, SETTINGS).hits_left
        == Game(entry("Ban"), Level.NOVICE, SETTINGS).hits_left
        == 3 + 6
    )


def test_S4_AC6_upper_and_lower_case_are_the_same_letter():
    assert Game(entry("AaBb"), Level.NOVICE, SETTINGS).hits_left == 2 + 6


def play_perfectly(game: Game, answer: str) -> None:
    for letter in dict.fromkeys(answer.lower()):  # each different letter once, in order
        if letter.isalpha():
            game.guess(letter)


@pytest.mark.parametrize("answer", ["Ab", "Banana", "Mississippi", "Hit Wit", "Mughal-E-Azam", "3 Idiots"])
@pytest.mark.parametrize("level,margin", [(Level.NOVICE, 6), (Level.EXPERT, 3)])
def test_S4_AC5_a_perfect_game_ends_with_the_margin_left_on_every_answer(answer, level, margin):
    game = Game(entry(answer), level, SETTINGS)
    play_perfectly(game, answer)
    assert game.result is Result.SOLVED
    assert game.hits_left == margin


def test_S3_AC1_new_game_has_clean_counters_and_no_result():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    assert (game.correct, game.miss) == (0, 0)
    assert game.guessed == frozenset()
    assert game.result is None


# --- Slice 2: guesses, counters, rejections --------------------------------

from hitwit.game import GuessVerdict  # noqa: E402


def test_S3_AC3_a_guess_reveals_every_matching_block():
    game = Game(entry("Banana"), Level.NOVICE, SETTINGS)
    outcome = game.guess("a")
    assert outcome is GuessVerdict.CORRECT
    assert shown(game) == "_a_a_a"


def test_S3_AC2_guess_is_case_insensitive_and_reveals_original_case():
    game = Game(entry("Banana"), Level.NOVICE, SETTINGS)
    game.guess("B")
    assert shown(game) == "B_____"


def test_S4_AC2_a_correct_guess_uses_one_hit_and_counts_as_correct():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    start = game.hits_left
    game.guess("c")
    assert game.hits_left == start - 1
    assert (game.correct, game.miss) == (1, 0)


def test_S4_AC2_a_wrong_guess_uses_one_hit_and_counts_as_miss():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    start = game.hits_left
    outcome = game.guess("z")
    assert outcome is GuessVerdict.MISS
    assert game.hits_left == start - 1
    assert (game.correct, game.miss) == (0, 1)
    assert shown(game) == "_____"


def test_S4_AC3_correct_plus_miss_equals_hits_used():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    start = game.hits_left
    for letter in "cxhzq":
        game.guess(letter)
    assert game.correct + game.miss == start - game.hits_left == 5
    assert (game.correct, game.miss) == (2, 3)


def test_S3_AC1_guessed_letters_are_recorded_in_upper_case():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    game.guess("c")
    game.guess("Z")
    assert game.guessed == frozenset({"C", "Z"})


@pytest.mark.parametrize("bad", ["", "ab", "1", "-", " ", "é", "ß", "Ａ"])
def test_S3_AC2_invalid_input_is_rejected_and_costs_nothing(bad):
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    start = game.hits_left
    assert game.guess(bad) is GuessVerdict.INVALID
    assert game.hits_left == start
    assert (game.correct, game.miss) == (0, 0)
    assert game.guessed == frozenset()


def test_S3_AC4_repeating_a_letter_is_rejected_and_costs_nothing():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    game.guess("c")
    after_first = game.hits_left
    assert game.guess("C") is GuessVerdict.ALREADY_GUESSED
    assert game.hits_left == after_first
    assert (game.correct, game.miss) == (1, 0)


def test_S3_AC4_repeating_a_wrong_letter_is_also_rejected():
    game = Game(entry("Chess"), Level.NOVICE, SETTINGS)
    game.guess("z")
    assert game.guess("z") is GuessVerdict.ALREADY_GUESSED
    assert game.miss == 1


# --- Slice 3: results ------------------------------------------------------

from hypothesis import given  # noqa: E402
from hypothesis import strategies as st  # noqa: E402

from hitwit.game import Result  # noqa: E402

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def test_S5_AC1_revealing_the_last_block_solves_the_game():
    game = Game(entry("Cab"), Level.NOVICE, SETTINGS)
    game.guess("c")
    game.guess("a")
    assert game.result is None
    game.guess("b")
    assert game.result is Result.SOLVED
    assert shown(game) == "Cab"


def test_S5_AC5_one_guess_can_solve_an_answer_made_of_one_letter():
    game = Game(entry("AAA"), Level.EXPERT, SETTINGS)
    game.guess("a")
    assert game.result is Result.SOLVED


def test_S5_AC5_punctuation_and_digits_never_need_guessing():
    game = Game(entry("3 Idiots!"), Level.NOVICE, SETTINGS)
    for letter in "idots":
        game.guess(letter)
    assert game.result is Result.SOLVED


def test_S5_AC2_running_out_of_hits_with_blocks_hidden_is_hits_over():
    game = Game(entry("Ab"), Level.EXPERT, SETTINGS)  # 2 letters + 3 = 5 hits
    for letter in "xyzqw":
        game.guess(letter)
    assert game.hits_left == 0
    assert game.result is Result.HITS_OVER


def test_S5_AC3_solving_with_the_last_hit_is_a_win_not_hits_over():
    game = Game(entry("Ab"), Level.EXPERT, SETTINGS)  # 5 hits
    for letter in "xyz":
        game.guess(letter)  # 2 hits left
    game.guess("a")  # 1 hit left
    assert game.hits_left == 1
    game.guess("b")  # uses the last hit and finishes the answer
    assert game.hits_left == 0
    assert game.result is Result.SOLVED


def test_S5_AC6_a_finished_game_rejects_guesses_and_keeps_its_result():
    game = Game(entry("Ab"), Level.EXPERT, SETTINGS)
    for letter in "xyzqw":
        game.guess(letter)
    snapshot = (game.hits_left, game.correct, game.miss, game.guessed, shown(game))
    assert game.guess("a") is GuessVerdict.GAME_OVER
    assert (game.hits_left, game.correct, game.miss, game.guessed, shown(game)) == snapshot
    assert game.result is Result.HITS_OVER


def test_S3_AC5_a_solved_game_rejects_further_guesses():
    game = Game(entry("Ab"), Level.NOVICE, SETTINGS)
    game.guess("a")
    game.guess("b")
    assert game.guess("z") is GuessVerdict.GAME_OVER
    assert game.result is Result.SOLVED
    assert game.miss == 0


@given(
    answer=st.text(alphabet=st.sampled_from(ALPHABET + " -3"), min_size=1, max_size=20).filter(
        lambda s: any(c in ALPHABET for c in s)
    ),
    level=st.sampled_from(list(Level)),
    guesses=st.lists(st.sampled_from(ALPHABET + "1 ?"), max_size=60),
)
def test_game_invariants_hold_for_any_sequence_of_guesses(answer, level, guesses):
    game = Game(entry(answer), level, SETTINGS)
    start = game.hits_left
    for g in guesses:
        game.guess(g)
        assert game.hits_left >= 0
        assert game.correct + game.miss == start - game.hits_left
        assert game.correct + game.miss == len(game.guessed)
    all_revealed = all(b.revealed for b in game.blocks)
    if all_revealed:
        assert game.result is Result.SOLVED
    elif game.hits_left == 0:
        assert game.result is Result.HITS_OVER
    else:
        assert game.result is None


# --- U7: the answer is shown only once the game has ended ------------------


def test_S14_AC1_the_answer_is_hidden_while_the_game_is_running():
    game = Game(entry("Cab"), Level.NOVICE, SETTINGS)
    assert game.answer is None
    game.guess("c")
    assert game.answer is None


def test_S14_AC1_the_answer_is_given_when_the_game_is_solved():
    game = Game(entry("Cab"), Level.NOVICE, SETTINGS)
    for letter in "cab":
        game.guess(letter)
    assert game.answer == "Cab"


def test_S14_AC1_the_answer_is_given_when_hits_run_out():
    game = Game(entry("Ab"), Level.EXPERT, SETTINGS)
    for letter in "xyzqw":
        game.guess(letter)
    assert game.result is Result.HITS_OVER
    assert game.answer == "Ab"
