"""U6 smoke tests. Seam: the real Streamlit app, driven with AppTest (S10, S11, S12)."""
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from hitwit.flow import MENU_ITEMS, playable_topic_keys
from hitwit.game import Level
from hitwit.helptext import help_sections
from hitwit.settings import load_settings

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")
SETTINGS = load_settings(ROOT / "settings.toml")


def open_app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=10)
    at.run()
    assert not at.exception, at.exception
    return at


def click(at: AppTest, key: str) -> AppTest:
    at.button(key=key).click().run()
    assert not at.exception, at.exception
    return at


def page_text(at: AppTest) -> str:
    parts = [e.value for e in at.title] + [e.value for e in at.header]
    parts += [e.value for e in at.subheader] + [e.value for e in at.markdown]
    parts += [e.value for e in at.caption]
    return "\n".join(parts)


def button_keys(at: AppTest) -> set[str]:
    return {b.key for b in at.button}


# --- Intro (S10) -----------------------------------------------------------


def test_S10_AC1_the_intro_shows_the_title_and_a_start_button():
    at = open_app()
    assert [t.value for t in at.title] == ["HIT WIT"]
    assert button_keys(at) == {"start"}


def test_S10_AC2_start_opens_the_main_menu():
    at = click(open_app(), "start")
    assert "Main menu" in page_text(at)
    assert "start" not in button_keys(at)


# --- Menu and Level (S11) --------------------------------------------------


def test_S11_AC1_the_menu_offers_every_topic_plus_help_and_exit():
    at = click(open_app(), "start")
    keys = button_keys(at)
    assert {f"topic_{k}" for k in playable_topic_keys()} <= keys
    assert {"help", "exit"} <= keys


def test_S11_AC1_the_menu_shows_the_five_topic_areas():
    at = click(open_app(), "start")
    shown = {s.value for s in at.subheader} | {b.label for b in at.button}
    for item in MENU_ITEMS:
        assert item.label in shown, item.label


def buttons_under_each_heading(at) -> dict[str, list[str]]:
    """Group the menu's button keys by the heading above them, in screen order.

    A group heading is a subheader. A section inside a group is a "####" heading, and its
    buttons are listed under "Group / Section".
    """
    groups: dict[str, list[str]] = {}
    group = section = None
    for element in at.main:
        if element.type == "subheader":
            group, section = element.value, None
            groups[group] = []
        elif element.type == "markdown" and element.value.startswith("#### "):
            section = element.value[5:]
            groups[f"{group} / {section}"] = []
        elif element.type == "button" and group is not None:
            groups[group if section is None else f"{group} / {section}"].append(element.key)
    return groups


def test_ADR0009_the_menu_has_groups_and_sections_with_headings():
    at = click(open_app(), "start")
    assert buttons_under_each_heading(at) == {
        "Entertainment": ["topic_serials"],
        "Entertainment / Advertisements": [
            "topic_ads_india",
            "topic_ads_australia",
            "topic_ads_international",
        ],
        "Entertainment / Cricket": [
            "topic_cricket",
            "topic_players",
            "topic_cricket_international",
        ],
        "Movies": ["topic_hollywood", "topic_bollywood"],
        "More topics": [
            "topic_miscellaneous",
            "topic_computers",
            "topic_science",
            "help",
            "exit",
        ],
    }


def test_ADR0008_nothing_on_the_menu_collapses():
    at = click(open_app(), "start")
    assert len(at.expander) == 0


def test_ADR0008_every_topic_tile_has_an_icon():
    at = click(open_app(), "start")
    for key in playable_topic_keys():
        assert at.button(key=f"topic_{key}").proto.icon.startswith(":material/"), key


def test_ADR0008_topic_tiles_are_not_in_columns_that_stack_on_a_phone():
    at = click(open_app(), "start")
    in_columns = {b.key for column in at.columns for b in column.button}
    assert not {f"topic_{k}" for k in playable_topic_keys()} & in_columns


def test_ADR0008_the_level_choices_are_icon_tiles_outside_stacking_columns():
    at = click(click(open_app(), "start"), "topic_cricket")
    for key in ("level_novice", "level_expert"):
        assert at.button(key=key).proto.icon.startswith(":material/"), key
    assert not {"level_novice", "level_expert"} & {
        b.key for column in at.columns for b in column.button
    }


def test_S11_AC2_the_sections_are_buttons_with_short_labels():
    at = click(open_app(), "start")
    labels = {b.key: b.label for b in at.button}
    assert labels["topic_serials"] == "Serials"
    assert [labels[k] for k in ("topic_ads_india", "topic_ads_australia", "topic_ads_international")] == [
        "India",
        "Australia",
        "International",
    ]
    assert [labels[k] for k in ("topic_cricket", "topic_players", "topic_cricket_international")] == [
        "Terms",
        "Players",
        "International",
    ]
    assert [labels[k] for k in ("topic_hollywood", "topic_bollywood")] == ["Hollywood", "Bollywood"]


def test_S11_AC3_picking_a_topic_opens_the_level_screen():
    at = click(click(open_app(), "start"), "topic_cricket")
    assert button_keys(at) >= {"level_novice", "level_expert", "back"}
    assert "Cricket" in page_text(at)


def test_S11_back_from_the_level_screen_returns_to_the_menu():
    at = click(click(click(open_app(), "start"), "topic_cricket"), "back")
    assert "Main menu" in page_text(at)


@pytest.mark.parametrize("topic", playable_topic_keys())
@pytest.mark.parametrize("level", ["novice", "expert"])
def test_S11_AC5_every_topic_and_level_starts_a_game_without_error(topic, level):
    at = open_app()
    for key in ("start", f"topic_{topic}", f"level_{level}"):
        click(at, key)
    text = page_text(at).lower()
    assert level in text


# --- Help (S12) and Exit (S10) ---------------------------------------------


def test_S12_AC1_help_shows_every_section():
    at = click(click(open_app(), "start"), "help")
    text = page_text(at)
    for section in help_sections(SETTINGS):
        assert section.title in text


def test_S12_AC2_help_shows_the_numbers_from_settings():
    at = click(click(open_app(), "start"), "help")
    text = page_text(at)
    assert f"{SETTINGS.clock_seconds} seconds" in text
    assert f"costs {SETTINGS.hint_cost} points" in text


def test_S12_AC3_help_has_a_way_back_to_the_menu():
    at = click(click(click(open_app(), "start"), "help"), "back")
    assert "Main menu" in page_text(at)


def test_S10_AC3_exit_from_the_menu_returns_to_the_intro():
    at = click(click(open_app(), "start"), "exit")
    assert button_keys(at) == {"start"}


def test_S10_AC3_exit_during_a_game_returns_to_the_intro_and_forgets_it():
    at = open_app()
    for key in ("start", "topic_science", "level_expert", "exit"):
        click(at, key)
    assert button_keys(at) == {"start"}
    click(at, "start")
    click(at, "topic_science")  # a fresh path: no leftover level
    assert "level_novice" in button_keys(at)


# --- Artwork on the Intro (S10-AC1) ----------------------------------------


def test_S10_AC1_the_intro_shows_the_dart_target_picture():
    at = open_app()
    types = {el.type for el in at.main}
    assert "image" in types, types


def test_ADR0008_the_intro_picture_has_alt_text():
    at = open_app()
    assert [i.proto.imgs[0].alt for i in at.get("image")] == ["A dart hitting a target"]


def test_ADR0008_help_and_exit_are_quiet_buttons_in_a_row_that_does_not_stack():
    at = click(open_app(), "start")
    assert not {"help", "exit"} & {b.key for c in at.columns for b in c.button}


def test_S10_AC1_start_is_the_one_primary_button_on_the_intro():
    at = open_app()
    assert at.button(key="start").proto.type == "primary"
    assert [b.key for b in at.button] == ["start"]


def plain(markdown: str) -> str:
    """The text of a Streamlit markdown string without its colour markup, such as :blue[word]."""
    return re.sub(r":[a-z-]+\[([^\]]*)\]", r"\1", markdown).replace("\u00a0", " ")


def test_S10_AC1_the_intro_explains_the_game_in_one_line_as_a_prominent_heading():
    at = open_app()
    headings = [plain(h.value) for h in at.subheader]
    assert headings == ["Guess the hidden word before your hits or your time run out."]


def test_S10_AC1_the_promise_picks_out_the_hidden_word_the_hits_and_the_time_in_colour():
    at = open_app()
    value = at.subheader[0].value
    for word in ("hidden word", "hits", "time"):
        assert re.search(rf":[a-z-]+\[{word}\]", value), word


def test_S10_AC1_the_intro_counts_the_topics_and_levels_from_the_data():
    text = page_text(open_app())
    assert f"{len(playable_topic_keys())} topics" in text
    assert f"{len(Level)} levels" in text


def test_S10_AC1_the_last_two_words_of_the_promise_never_split_across_lines():
    value = open_app().subheader[0].value
    assert value.endswith("run\u00a0out.")  # a no-break space keeps "run out." together
