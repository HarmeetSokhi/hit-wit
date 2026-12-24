"""U5 Alphabet Box. Seam: AlphabetBox(level, settings), choices(guessed), scroll_left/right."""
import string
from dataclasses import replace
from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

from hitwit.alphabet import AlphabetBox
from hitwit.game import Level
from hitwit.settings import load_settings

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = load_settings(ROOT / "settings.toml")  # expert_window_size = 6


def letters(box: AlphabetBox, guessed=frozenset()) -> str:
    return "".join(choice.letter for choice in box.choices(guessed))


# --- Slice 1: Novice grid and Expert start window --------------------------


def test_S9_AC1_novice_shows_all_26_letters_in_order():
    box = AlphabetBox(Level.NOVICE, SETTINGS)
    assert letters(box) == string.ascii_uppercase


def test_S9_AC2_expert_starts_with_a_to_f():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    assert letters(box) == "ABCDEF"


def test_S9_AC6_expert_window_size_comes_from_settings():
    four = replace(SETTINGS, expert_window_size=4)
    assert letters(AlphabetBox(Level.EXPERT, four)) == "ABCD"


def test_S9_AC6_a_window_as_big_as_the_alphabet_shows_everything_and_cannot_scroll():
    full = replace(SETTINGS, expert_window_size=26)
    box = AlphabetBox(Level.EXPERT, full)
    assert letters(box) == string.ascii_uppercase
    assert (box.can_scroll_left, box.can_scroll_right) == (False, False)


def test_S9_AC1_novice_cannot_scroll_and_scrolling_changes_nothing():
    box = AlphabetBox(Level.NOVICE, SETTINGS)
    assert (box.can_scroll_left, box.can_scroll_right) == (False, False)
    box.scroll_right()
    box.scroll_left()
    assert letters(box) == string.ascii_uppercase


def test_S9_AC1_cells_start_unguessed():
    box = AlphabetBox(Level.NOVICE, SETTINGS)
    assert not any(choice.guessed for choice in box.choices(frozenset()))


# --- Slice 2: scrolling limits and guessed marks ---------------------------


def test_S9_AC3_scroll_right_moves_the_window_by_one_letter():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    box.scroll_right()
    assert letters(box) == "BCDEFG"
    box.scroll_right()
    assert letters(box) == "CDEFGH"


def test_S9_AC3_scroll_right_stops_when_the_window_ends_at_z():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    for _ in range(100):
        box.scroll_right()
    assert letters(box) == "UVWXYZ"
    assert box.can_scroll_right is False
    assert box.can_scroll_left is True


def test_S9_AC3_it_takes_exactly_twenty_scrolls_to_reach_the_end():
    box = AlphabetBox(Level.EXPERT, SETTINGS)  # 26 letters, window 6: 20 steps
    for _ in range(19):
        box.scroll_right()
    assert box.can_scroll_right is True
    box.scroll_right()
    assert box.can_scroll_right is False


def test_S9_AC4_scroll_left_moves_the_window_back_by_one_letter():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    box.scroll_right()
    box.scroll_right()
    box.scroll_left()
    assert letters(box) == "BCDEFG"


def test_S9_AC4_scroll_left_stops_when_the_window_starts_at_a():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    box.scroll_left()
    assert letters(box) == "ABCDEF"
    assert box.can_scroll_left is False
    assert box.can_scroll_right is True


def test_S9_AC5_guessed_letters_inside_the_window_are_marked():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    choices = box.choices(frozenset({"B", "E"}))
    assert [(c.letter, c.guessed) for c in choices] == [
        ("A", False),
        ("B", True),
        ("C", False),
        ("D", False),
        ("E", True),
        ("F", False),
    ]


def test_S9_AC5_guessed_letters_outside_the_window_are_marked_when_scrolled_into_view():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    guessed = frozenset({"Z", "M"})
    assert not any(c.guessed for c in box.choices(guessed))  # A-F: none of them
    for _ in range(100):
        box.scroll_right()
    assert [(c.letter, c.guessed) for c in box.choices(guessed)][-1] == ("Z", True)


def test_S9_AC1_novice_marks_guessed_letters_and_ignores_case():
    box = AlphabetBox(Level.NOVICE, SETTINGS)
    marked = {c.letter for c in box.choices({"q", "X"}) if c.guessed}
    assert marked == {"Q", "X"}


def test_S9_marking_depends_only_on_the_guessed_letters_passed_in():
    box = AlphabetBox(Level.NOVICE, SETTINGS)
    box.choices({"A"})
    assert not any(c.guessed for c in box.choices(frozenset()))


@given(
    size=st.integers(min_value=1, max_value=26),
    moves=st.lists(st.sampled_from(["left", "right"]), max_size=80),
)
def test_S9_the_window_always_stays_inside_the_alphabet(size, moves):
    box = AlphabetBox(Level.EXPERT, replace(SETTINGS, expert_window_size=size))
    for move in moves:
        box.scroll_left() if move == "left" else box.scroll_right()
        shown = letters(box)
        assert len(shown) == size
        assert shown in string.ascii_uppercase


def test_S9_AC4_scrolling_left_from_deeper_in_moves_back_exactly_one_letter():
    box = AlphabetBox(Level.EXPERT, SETTINGS)
    for _ in range(3):
        box.scroll_right()
    assert letters(box) == "DEFGHI"
    box.scroll_left()
    assert letters(box) == "CDEFGH"
    box.scroll_left()
    assert letters(box) == "BCDEFG"
