"""S2-AC3, AC4, AC5: no repeats until the list is used up. Seam: WordDeck(entries, rng).draw()."""
import random

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from hitwit.deck import WordDeck
from hitwit.words import Entry


def entries(n: int) -> list[Entry]:
    return [Entry(answer=f"Word{chr(65 + i)}", hints=("h1", "h2")) for i in range(n)]


def test_S2_AC3_every_answer_once_before_any_repeat():
    deck = WordDeck(entries(5), random.Random(1))
    first_cycle = [deck.draw().answer for _ in range(5)]
    assert sorted(first_cycle) == sorted(e.answer for e in entries(5))


def test_S2_AC3_second_cycle_also_gives_every_answer_once():
    deck = WordDeck(entries(4), random.Random(2))
    [deck.draw() for _ in range(4)]
    second = [deck.draw().answer for _ in range(4)]
    assert sorted(second) == sorted(e.answer for e in entries(4))


@given(seed=st.integers(), n=st.integers(min_value=2, max_value=8))
@settings(max_examples=200)
def test_S2_AC4_first_of_new_cycle_differs_from_last_of_old(seed, n):
    deck = WordDeck(entries(n), random.Random(seed))
    drawn = [deck.draw().answer for _ in range(n * 3)]
    for end_of_cycle in range(n - 1, len(drawn) - 1, n):
        assert drawn[end_of_cycle] != drawn[end_of_cycle + 1]


def test_S2_AC5_one_answer_topic_repeats_without_error():
    deck = WordDeck(entries(1), random.Random(3))
    assert [deck.draw().answer for _ in range(3)] == ["WordA"] * 3


def test_S2_AC3_empty_list_is_rejected():
    with pytest.raises(ValueError, match="at least one"):
        WordDeck([], random.Random(0))


def test_S2_AC3_same_seed_gives_same_order():
    a = WordDeck(entries(6), random.Random(42))
    b = WordDeck(entries(6), random.Random(42))
    assert [a.draw().answer for _ in range(12)] == [b.draw().answer for _ in range(12)]


@given(seed=st.integers(), n=st.integers(min_value=1, max_value=8))
@settings(max_examples=200)
def test_S2_AC3_every_cycle_contains_every_answer_exactly_once(seed, n):
    """Also covers the cycle boundary, where the deck swaps to avoid a repeat."""
    deck = WordDeck(entries(n), random.Random(seed))
    expected = sorted(e.answer for e in entries(n))
    for _ in range(6):
        cycle = sorted(deck.draw().answer for _ in range(n))
        assert cycle == expected
