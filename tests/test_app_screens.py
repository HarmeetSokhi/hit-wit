"""U6 smoke tests. Seam: the real Streamlit app, driven with AppTest (S10, S11, S12)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from hitwit.flow import MENU_ITEMS, playable_topic_keys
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
    shown = {e.label for e in at.expander} | {b.label for b in at.button}
    for item in MENU_ITEMS:
        assert item.label in shown, item.label


def test_ADR0008_entertainment_is_an_open_group_holding_its_four_sub_topics():
    at = click(open_app(), "start")
    assert [e.label for e in at.expander] == ["Entertainment"]
    group = at.expander[0]
    assert group.proto.expanded is True
    assert [b.key for b in group.button] == [
        "topic_serials",
        "topic_advertisements",
        "topic_cricket",
        "topic_players",
    ]


def test_ADR0008_help_and_exit_sit_outside_the_entertainment_group():
    at = click(open_app(), "start")
    inside = {b.key for b in at.expander[0].button}
    assert not {"help", "exit", "topic_movies", "topic_science"} & inside


def test_S11_AC2_entertainment_sub_topics_are_buttons_with_their_labels():
    at = click(open_app(), "start")
    labels = {b.key: b.label for b in at.button}
    assert labels["topic_serials"] == "Serials"
    assert labels["topic_advertisements"] == "Advertisements"
    assert labels["topic_cricket"] == "Cricket"
    assert labels["topic_players"] == "Players"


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
