"""U7 smoke tests. Seam: the real Streamlit app, driven with AppTest, a fake clock and fixed words."""
import string

import pytest
from helpers import FakeClock, button_keys, click, metrics, open_app, page_text

import hitwit.ui as ui
from hitwit.words import Entry, Topic


def words(*answers: str) -> Topic:
    return Topic("T", tuple(Entry(a, ("h one", "h two")) for a in answers))


@pytest.fixture
def clock(monkeypatch):
    fake = FakeClock()
    monkeypatch.setattr(ui, "_now", fake)
    return fake


@pytest.fixture
def one_answer(monkeypatch):
    """Every topic holds the single answer 'Ab', so a game is fully predictable."""
    topics = {key: words("Ab") for key in ("cricket", "science", "hollywood", "ads_india", "ads_australia", "ads_international", "players", "cricket_international")}
    monkeypatch.setattr(ui, "_load_topics", lambda: topics)


def start_game(topic="cricket", level="novice"):
    at = open_app()
    for key in ("start", f"topic_{topic}", f"level_{level}"):
        click(at, key)
    return at


# --- The game screen (S13) -------------------------------------------------


def test_S13_AC1_the_game_screen_shows_the_topic_level_counters_and_clock(clock, one_answer):
    at = start_game("cricket", "novice")
    assert "Cricket terms - Novice" in page_text(at)
    assert metrics(at) == {"Correct": "0", "Miss": "0", "Hits left": "8"}  # "Ab": 2 + 6
    assert "Time left: 120 seconds" in page_text(at)
    assert {"hint", "exit"} <= button_keys(at)


def test_S13_AC1_the_game_screen_draws_the_blocks_the_clock_and_the_bulb(clock, one_answer):
    at = start_game()
    assert [el.type for el in at.main].count("image") == 3


def test_S13_AC1_novice_shows_all_twenty_six_letters(clock, one_answer):
    at = start_game(level="novice")
    letters = {k for k in button_keys(at) if k.startswith("letter_")}
    assert letters == {f"letter_{c}" for c in string.ascii_uppercase}
    assert not {"scroll_left", "scroll_right"} & button_keys(at)


def test_S13_AC1_a_correct_guess_updates_the_counters_and_disables_the_letter(clock, one_answer):
    at = click(start_game(), "letter_A")
    assert metrics(at) == {"Correct": "1", "Miss": "0", "Hits left": "7"}
    assert at.button(key="letter_A").disabled
    assert not at.button(key="letter_B").disabled


def test_S13_AC1_a_wrong_guess_counts_as_a_miss(clock, one_answer):
    at = click(start_game(), "letter_Z")
    assert metrics(at) == {"Correct": "0", "Miss": "1", "Hits left": "7"}


def test_S13_AC2_the_clock_text_follows_the_time_that_has_gone(clock, one_answer):
    at = start_game()
    clock.advance(30)
    at = click(at, "letter_Z")
    assert "Time left: 90 seconds" in page_text(at)


def test_S13_AC2_the_clock_text_says_one_second_in_the_singular(clock, one_answer):
    at = start_game()
    clock.advance(119)
    at = click(at, "letter_Z")
    assert "Time left: 1 second" in page_text(at)
    assert "1 seconds" not in page_text(at)


# --- Expert scrolling (S9 in the real app) ---------------------------------


def test_S9_AC2_expert_shows_six_letters_and_two_scroll_buttons(clock, one_answer):
    at = start_game(level="expert")
    letters = {k for k in button_keys(at) if k.startswith("letter_")}
    assert letters == {f"letter_{c}" for c in "ABCDEF"}
    assert at.button(key="scroll_left").disabled
    assert not at.button(key="scroll_right").disabled


def test_S9_AC3_scrolling_right_moves_the_window_by_one_letter(clock, one_answer):
    at = click(start_game(level="expert"), "scroll_right")
    letters = {k for k in button_keys(at) if k.startswith("letter_")}
    assert letters == {f"letter_{c}" for c in "BCDEFG"}
    assert not at.button(key="scroll_left").disabled
    at = click(at, "scroll_left")
    assert {k for k in button_keys(at) if k.startswith("letter_")} == {
        f"letter_{c}" for c in "ABCDEF"
    }


def test_S9_AC5_a_guessed_letter_stays_disabled_after_scrolling_away_and_back(clock, one_answer):
    at = click(start_game(level="expert"), "letter_A")
    at = click(at, "scroll_right")  # A is now outside the window
    at = click(at, "scroll_left")
    assert at.button(key="letter_A").disabled


# --- Hints (S8 in the real app) --------------------------------------------


def test_S8_AC1_the_hint_button_shows_the_hints_one_at_a_time(clock, one_answer):
    at = start_game()
    assert "100" in at.button(key="hint").label  # the cost is visible before pressing
    at = click(at, "hint")
    assert [i.value for i in at.info] == ["h one"]
    at = click(at, "hint")
    assert [i.value for i in at.info] == ["h one", "h two"]
    assert at.button(key="hint").disabled


def test_S8_AC3_each_hint_lowers_the_final_score(clock, one_answer):
    at = start_game()
    click(at, "hint")
    click(at, "letter_A")
    click(at, "letter_B")
    # 500 + 6 hits x 50 + 120 seconds x 10 - 1 hint x 100
    assert "SCORE: 1900" in page_text(at)


# --- Results (S14) ---------------------------------------------------------


def test_S14_AC1_solving_shows_you_did_it_the_answer_and_the_score(clock, one_answer):
    at = start_game()
    click(at, "letter_A")
    click(at, "letter_B")
    text = page_text(at)
    assert "YOU DID IT" in text
    assert "The answer was: **Ab**" in text
    assert "SCORE: 2000" in text  # 500 + 6 x 50 + 120 x 10


def test_S14_AC1_expert_doubles_the_score(clock, one_answer):
    at = start_game(level="expert")
    click(at, "letter_A")
    click(at, "letter_B")
    assert "SCORE: 3700" in page_text(at)  # (500 + 3 x 50 + 120 x 10) x 2


def test_S14_AC1_running_out_of_hits_shows_hits_over_and_a_zero_score(clock, one_answer):
    at = start_game(level="expert")  # "Ab": 5 hits
    for key in ("letter_C", "letter_D", "letter_E", "letter_F", "scroll_right", "letter_G"):
        click(at, key)
    text = page_text(at)
    assert "HITS OVER" in text
    assert "The answer was: **Ab**" in text
    assert "SCORE: 0" in text


def test_S14_AC1_a_guess_after_the_time_is_up_shows_time_over(clock, one_answer):
    at = start_game()
    clock.advance(500)
    click(at, "letter_A")
    text = page_text(at)
    assert "TIME OVER" in text
    assert "SCORE: 0" in text


def test_S13_AC5_the_game_moves_to_the_result_without_any_click_when_time_is_up(clock, one_answer):
    at = start_game()
    clock.advance(500)
    at.run()
    assert not at.exception
    assert "TIME OVER" in page_text(at)


def test_S14_AC2_play_again_starts_a_fresh_game_with_the_same_topic_and_level(clock, one_answer):
    at = start_game("science", "expert")
    click(at, "letter_A")
    click(at, "letter_B")
    at = click(at, "play_again")
    text = page_text(at)
    assert "T - Expert" not in text  # the header uses the menu label, not the file's topic name
    assert "Science - Expert" in text
    assert metrics(at) == {"Correct": "0", "Miss": "0", "Hits left": "5"}


def test_S14_AC3_change_topic_or_level_opens_the_main_menu(clock, one_answer):
    at = start_game()
    click(at, "letter_A")
    click(at, "letter_B")
    at = click(at, "change")
    assert "Main menu" in page_text(at)


def test_S14_AC4_quit_returns_to_the_intro(clock, one_answer):
    at = start_game()
    click(at, "letter_A")
    click(at, "letter_B")
    at = click(at, "quit")
    assert button_keys(at) == {"start"}


def test_S14_the_result_screen_offers_exactly_three_choices(clock, one_answer):
    at = start_game()
    click(at, "letter_A")
    click(at, "letter_B")
    assert button_keys(at) == {"play_again", "change", "quit"}


def test_S14_AC2_play_again_gives_a_different_answer_while_the_list_lasts(monkeypatch, clock):
    topics = {"cricket": words("Ab", "Cd")}
    monkeypatch.setattr(ui, "_load_topics", lambda: topics)

    def play_to_result(at) -> str:
        for letter in string.ascii_uppercase:
            if "play_again" in button_keys(at):
                break
            click(at, f"letter_{letter}")
        text = page_text(at)
        return next(line for line in text.splitlines() if line.startswith("The answer was"))

    at = start_game()
    first = play_to_result(at)
    click(at, "play_again")
    second = play_to_result(at)
    assert first != second
    assert {first, second} == {"The answer was: **Ab**", "The answer was: **Cd**"}


def test_S14_a_new_game_after_a_result_starts_with_a_full_clock(clock, one_answer):
    at = start_game()
    clock.advance(40)
    click(at, "letter_A")
    click(at, "letter_B")
    click(at, "play_again")
    assert "Time left: 120 seconds" in page_text(at)


def test_S10_AC3_exit_during_a_game_returns_to_the_intro(clock, one_answer):
    at = start_game()
    click(at, "exit")
    assert button_keys(at) == {"start"}


# --- Phone-safe layout and accessibility (ADR 0008, Streamlit guidance) ----


def alt_texts(at) -> list[str]:
    return [image.proto.imgs[0].alt for image in at.get("image")]


def buttons_inside_columns(at) -> set[str]:
    """Keys of buttons that sit in a st.columns block. Those stack into one column on a phone."""
    return {b.key for column in at.columns for b in column.button}


def test_ADR0008_novice_letters_are_not_in_columns_that_stack_on_a_phone(clock, one_answer):
    at = start_game(level="novice")
    letters = {k for k in button_keys(at) if k.startswith("letter_")}
    assert len(letters) == 26
    assert not letters & buttons_inside_columns(at)


def test_ADR0008_expert_letters_and_scroll_buttons_are_not_in_stacking_columns(clock, one_answer):
    at = start_game(level="expert")
    keys = {k for k in button_keys(at) if k.startswith("letter_") or k.startswith("scroll_")}
    assert len(keys) == 8
    assert not keys & buttons_inside_columns(at)


def test_ADR0008_the_scroll_buttons_are_icon_only_with_a_name_for_screen_readers(clock, one_answer):
    at = start_game(level="expert")
    left, right = at.button(key="scroll_left"), at.button(key="scroll_right")
    assert (left.label, right.label) == ("", "")
    assert left.proto.icon == ":material/chevron_left:"
    assert right.proto.icon == ":material/chevron_right:"
    assert "left" in left.help.lower() and "right" in right.help.lower()


def test_ADR0008_every_game_picture_has_alt_text_that_never_names_a_hidden_letter(clock, one_answer):
    at = start_game()
    assert alt_texts(at) == ["0 of 2 letters found", "Hint bulb: off", "120 seconds left"]
    at = click(at, "letter_A")
    assert alt_texts(at)[0] == "1 of 2 letters found"
    at = click(at, "hint")
    assert alt_texts(at)[1] == "Hint bulb: on"


def test_ADR0008_the_result_picture_has_alt_text(clock, one_answer):
    at = start_game()
    click(at, "letter_A")
    click(at, "letter_B")
    assert alt_texts(at) == ["2 of 2 letters found"]


# --- A compact game screen that does not become a long column on a phone ---


def test_ADR0008_the_game_screen_uses_no_stacking_columns(clock, one_answer):
    for level in ("novice", "expert"):
        at = start_game(level=level)
        assert len(at.columns) == 0, level


def test_ADR0008_the_counters_stay_together_in_one_row(clock, one_answer):
    at = start_game()
    order = [el.type for el in at.main]
    first = order.index("metric")
    assert order[first : first + 3] == ["metric", "metric", "metric"]
    assert [m.label for m in at.metric] == ["Correct", "Miss", "Hits left"]


def test_ADR0008_the_picture_order_is_blocks_then_bulb_then_clock(clock, one_answer):
    at = start_game()
    assert alt_texts(at) == ["0 of 2 letters found", "Hint bulb: off", "120 seconds left"]


# --- Giving the score a purpose (S14-AC6 to AC11) --------------------------


def win(at, *, hint=False) -> None:
    if hint:
        click(at, "hint")
    click(at, "letter_A")
    click(at, "letter_B")


def lose_novice(at) -> None:
    for letter in "CDEFGHIJ":  # "Ab" has 8 hits on Novice, and none of these is in it
        click(at, f"letter_{letter}")


def lose_expert(at) -> None:
    for key in ("letter_C", "letter_D", "letter_E", "letter_F", "scroll_right", "letter_G"):
        click(at, key)


def test_S14_AC6_the_result_shows_the_highest_score_the_level_allows(clock, one_answer):
    at = start_game(level="novice")
    win(at)
    assert "Out of 2000 possible" in page_text(at)
    at = start_game(level="expert")
    win(at)
    assert "Out of 3700 possible" in page_text(at)


def test_S14_AC6_a_lost_game_still_shows_what_was_possible(clock, one_answer):
    at = start_game(level="expert")
    lose_expert(at)
    assert "SCORE: 0" in page_text(at)
    assert "Out of 3700 possible" in page_text(at)


def test_S14_AC7_AC8_the_first_win_shows_the_best_and_new_best(clock, one_answer):
    at = start_game()
    win(at)
    text = page_text(at)
    assert "Best on Cricket terms, Novice: 2000" in text
    assert "New best!" in text


def test_S14_AC11_a_win_shows_a_sentence_to_copy(clock, one_answer):
    at = start_game()
    win(at)
    assert [c.value for c in at.code] == ["I scored 2000 on HIT WIT: Cricket terms, Novice. Can you beat it?"]


def test_S14_AC11_the_sentence_uses_the_score_after_hints(clock, one_answer):
    at = start_game(level="expert")
    win(at, hint=True)
    assert [c.value for c in at.code] == [
        "I scored 3500 on HIT WIT: Cricket terms, Expert. Can you beat it?"  # (1850 - 100) x 2
    ]


def test_S14_AC8_a_lower_score_keeps_the_best_and_is_not_a_new_best(clock, one_answer):
    at = start_game()
    win(at)
    click(at, "play_again")
    win(at, hint=True)  # 1900, below 2000
    text = page_text(at)
    assert "SCORE: 1900" in text
    assert "Best on Cricket terms, Novice: 2000" in text
    assert "New best!" not in text


def test_S14_AC8_a_higher_score_beats_the_best(clock, one_answer):
    at = start_game()
    win(at, hint=True)  # 1900
    click(at, "play_again")
    win(at)  # 2000
    text = page_text(at)
    assert "Best on Cricket terms, Novice: 2000" in text
    assert "New best!" in text


def test_S14_AC8_asking_again_on_the_same_result_does_not_change_the_answer(clock, one_answer):
    at = start_game()
    win(at)
    at.run()
    assert "New best!" in page_text(at)
    assert "Best on Cricket terms, Novice: 2000" in page_text(at)


def test_S14_AC9_a_loss_shows_no_new_best_no_best_and_no_sentence(clock, one_answer):
    at = start_game(level="expert")
    lose_expert(at)
    text = page_text(at)
    assert "New best!" not in text
    assert "Best on" not in text
    assert len(at.code) == 0


def test_S14_AC9_a_loss_after_a_win_shows_the_old_best_and_no_new_best(clock, one_answer):
    at = start_game()
    win(at)
    click(at, "play_again")
    lose_novice(at)
    text = page_text(at)
    assert "HITS OVER" in text
    assert "Best on Cricket terms, Novice: 2000" in text
    assert "New best!" not in text
    assert len(at.code) == 0


def test_S14_AC10_each_level_keeps_its_own_best(clock, one_answer):
    at = start_game(level="novice")
    win(at)
    click(at, "change")
    for key in ("topic_cricket", "level_expert"):
        click(at, key)
    win(at)
    text = page_text(at)
    assert "Best on Cricket terms, Expert: 3700" in text
    assert "New best!" in text


def test_S14_AC10_each_topic_keeps_its_own_best(clock, one_answer):
    at = start_game("cricket")
    win(at)
    click(at, "change")
    for key in ("topic_science", "level_novice"):
        click(at, key)
    win(at)
    assert "Best on Science, Novice: 2000" in page_text(at)


# --- Full topic names on the game and result screens (S11-AC6) --------------


@pytest.mark.parametrize(
    "key,full_name",
    [
        ("ads_india", "Indian ads"),
        ("ads_australia", "Australian ads"),
        ("ads_international", "International ads"),
        ("cricket", "Cricket terms"),
        ("players", "Cricket players"),
        ("cricket_international", "International cricket"),
    ],
)
def test_S11_AC6_the_game_header_names_the_topic_in_full(clock, one_answer, key, full_name):
    at = start_game(key, "expert")
    assert f"{full_name} - Expert" in page_text(at)


def test_S11_AC6_the_level_screen_names_the_topic_in_full(clock, one_answer):
    at = click(click(open_app(), "start"), "topic_ads_australia")
    assert "Topic: Australian ads" in page_text(at)


def test_S11_AC6_the_best_score_and_the_share_line_use_the_full_name(clock, one_answer):
    at = start_game("cricket_international")
    click(at, "letter_A")
    click(at, "letter_B")
    text = page_text(at)
    assert "Best on International cricket, Novice: 2000" in text
    assert [c.value for c in at.code] == [
        "I scored 2000 on HIT WIT: International cricket, Novice. Can you beat it?"
    ]


def test_S11_AC6_two_sections_with_the_same_short_label_keep_separate_bests(clock, one_answer):
    at = start_game("cricket_international")  # the International section of cricket
    click(at, "letter_A")
    click(at, "letter_B")
    click(at, "change")
    for key in ("topic_ads_international", "level_novice"):
        click(at, key)  # the International section of ads
    click(at, "letter_A")
    click(at, "letter_B")
    text = page_text(at)
    assert "Best on International ads, Novice: 2000" in text
    assert "New best!" in text
