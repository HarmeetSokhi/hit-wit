"""U6 navigation. Seam: Flow (screens, selected topic and level). No Streamlit involved."""
from pathlib import Path

import pytest

from hitwit.flow import MENU_ITEMS, Flow, FlowError, Screen, playable_topic_keys, topic_title
from hitwit.game import Level
from hitwit.words import load_all_topics

ROOT = Path(__file__).resolve().parents[1]


# --- The menu itself (S11-AC1, AC2) ----------------------------------------


def test_S11_AC1_main_menu_lists_the_five_topic_areas_in_order():
    assert [item.label for item in MENU_ITEMS] == [
        "Entertainment",
        "Miscellaneous",
        "Computers",
        "Science",
        "Movies",
    ]


def test_S11_AC2_entertainment_holds_serials_and_two_sections():
    entertainment = MENU_ITEMS[0]
    assert [c.label for c in entertainment.children] == ["Serials", "Advertisements", "Cricket"]
    assert [bool(c.children) for c in entertainment.children] == [False, True, True]


def section(group_label: str, section_label: str):
    entertainment = MENU_ITEMS[0]
    return next(c for c in entertainment.children if c.label == section_label)


def test_S11_AC2_advertisements_has_india_australia_and_international():
    ads = section("Entertainment", "Advertisements")
    assert [c.label for c in ads.children] == ["India", "Australia", "International"]
    assert [c.key for c in ads.children] == ["ads_india", "ads_australia", "ads_international"]


def test_S11_AC2_cricket_has_terms_players_and_international():
    cricket = section("Entertainment", "Cricket")
    assert [c.label for c in cricket.children] == ["Terms", "Players", "International"]
    assert [c.key for c in cricket.children] == ["cricket", "players", "cricket_international"]


def test_S11_AC2_only_entertainment_and_movies_have_sub_topics():
    assert [bool(item.children) for item in MENU_ITEMS] == [True, False, False, False, True]


def test_S11_AC2_movies_has_hollywood_and_bollywood():
    movies = next(item for item in MENU_ITEMS if item.label == "Movies")
    assert [c.label for c in movies.children] == ["Hollywood", "Bollywood"]
    assert [c.key for c in movies.children] == ["hollywood", "bollywood"]


def test_S11_AC1_every_playable_menu_entry_has_a_word_file():
    topics = load_all_topics(ROOT / "data" / "words")
    assert set(playable_topic_keys()) == set(topics)


def test_S11_AC1_every_topic_title_matches_the_topic_name_in_its_word_file():
    topics = load_all_topics(ROOT / "data" / "words")
    for key in playable_topic_keys():
        assert topic_title(key) == topics[key].name, key


def test_S11_AC6_a_tile_label_can_be_short_but_the_topic_title_is_full():
    assert topic_title("ads_india") == "Indian ads"
    assert topic_title("ads_australia") == "Australian ads"
    assert topic_title("ads_international") == "International ads"
    assert topic_title("cricket") == "Cricket terms"
    assert topic_title("players") == "Cricket players"
    assert topic_title("cricket_international") == "International cricket"
    assert topic_title("hollywood") == "Hollywood"
    assert topic_title("serials") == "Serials"


def test_S11_AC6_an_unknown_topic_has_no_title():
    with pytest.raises(FlowError, match="nonsense"):
        topic_title("nonsense")


def test_S11_AC8_no_two_topics_share_a_title_and_no_topic_is_listed_twice():
    keys = playable_topic_keys()
    assert len(keys) == len(set(keys)) == 12
    titles = [topic_title(k) for k in keys]
    assert len(titles) == len(set(titles))


# --- Moving between screens ------------------------------------------------


def test_S10_AC1_the_flow_starts_on_the_intro():
    flow = Flow()
    assert flow.screen is Screen.INTRO
    assert (flow.topic, flow.level) == (None, None)


def test_S10_AC2_start_opens_the_main_menu():
    flow = Flow()
    flow.start()
    assert flow.screen is Screen.MENU


def test_S11_AC3_picking_a_topic_opens_the_level_screen():
    flow = Flow()
    flow.start()
    flow.pick_topic("cricket")
    assert flow.screen is Screen.LEVEL
    assert flow.topic == "cricket"


def test_S11_AC4_picking_a_level_starts_a_game_for_that_topic_and_level():
    flow = Flow()
    flow.start()
    flow.pick_topic("science")
    flow.pick_level(Level.EXPERT)
    assert flow.screen is Screen.GAME
    assert (flow.topic, flow.level) == ("science", Level.EXPERT)


def test_S11_AC4_every_topic_and_level_can_be_reached():
    for key in playable_topic_keys():
        for level in Level:
            flow = Flow()
            flow.start()
            flow.pick_topic(key)
            flow.pick_level(level)
            assert (flow.screen, flow.topic, flow.level) == (Screen.GAME, key, level)


def test_S11_AC3_a_group_name_cannot_be_picked_as_a_topic():
    flow = Flow()
    flow.start()
    with pytest.raises(FlowError, match="entertainment"):
        flow.pick_topic("entertainment")
    assert flow.screen is Screen.MENU


@pytest.mark.parametrize("group", ["movies", "advertisements", "cricket_group"])
def test_S11_AC7_a_group_name_cannot_be_picked_as_a_topic(group):
    flow = Flow()
    flow.start()
    with pytest.raises(FlowError, match=group):
        flow.pick_topic(group)
    assert flow.screen is Screen.MENU


def test_S11_AC3_an_unknown_topic_is_refused():
    flow = Flow()
    flow.start()
    with pytest.raises(FlowError, match="nonsense"):
        flow.pick_topic("nonsense")
    assert flow.screen is Screen.MENU


def test_S12_AC3_help_opens_from_the_menu_and_back_returns_to_it():
    flow = Flow()
    flow.start()
    flow.open_help()
    assert flow.screen is Screen.HELP
    flow.back()
    assert flow.screen is Screen.MENU


def test_S11_back_from_the_level_screen_returns_to_the_menu_and_forgets_the_topic():
    flow = Flow()
    flow.start()
    flow.pick_topic("hollywood")
    flow.back()
    assert flow.screen is Screen.MENU
    assert flow.topic is None


def test_S10_AC3_exit_from_the_menu_returns_to_the_intro():
    flow = Flow()
    flow.start()
    flow.exit()
    assert flow.screen is Screen.INTRO


def test_S10_AC3_exit_clears_a_game_in_progress():
    flow = Flow()
    flow.start()
    flow.pick_topic("computers")
    flow.pick_level(Level.NOVICE)
    flow.exit()
    assert flow.screen is Screen.INTRO
    assert (flow.topic, flow.level) == (None, None)


@pytest.mark.parametrize(
    "setup,action",
    [
        ([], lambda f: f.pick_topic("cricket")),  # on the intro
        ([], lambda f: f.pick_level(Level.NOVICE)),
        ([], lambda f: f.open_help()),
        ([], lambda f: f.back()),
        (["start"], lambda f: f.start()),  # already on the menu
        (["start"], lambda f: f.pick_level(Level.NOVICE)),  # no topic yet
        (["start"], lambda f: f.back()),  # nothing to go back to
        (["start", "help"], lambda f: f.pick_topic("cricket")),
        (["start", "topic"], lambda f: f.open_help()),
        (["start", "topic"], lambda f: f.pick_topic("science")),
    ],
)
def test_S10_moves_that_do_not_fit_the_current_screen_are_refused(setup, action):
    flow = Flow()
    for step in setup:
        {
            "start": flow.start,
            "help": flow.open_help,
            "topic": lambda: flow.pick_topic("cricket"),
        }[step]()
    before = (flow.screen, flow.topic, flow.level)
    with pytest.raises(FlowError):
        action(flow)
    assert (flow.screen, flow.topic, flow.level) == before


# --- U7: the Result screen -------------------------------------------------


def playing(topic="cricket", level=Level.EXPERT) -> Flow:
    flow = Flow()
    flow.start()
    flow.pick_topic(topic)
    flow.pick_level(level)
    return flow


def test_S14_AC1_a_finished_game_opens_the_result_screen():
    flow = playing()
    flow.finish()
    assert flow.screen is Screen.RESULT
    assert (flow.topic, flow.level) == ("cricket", Level.EXPERT)


def test_S14_AC2_play_again_returns_to_a_game_with_the_same_topic_and_level():
    flow = playing("science", Level.NOVICE)
    flow.finish()
    flow.play_again()
    assert flow.screen is Screen.GAME
    assert (flow.topic, flow.level) == ("science", Level.NOVICE)


def test_S14_AC3_change_opens_the_main_menu_and_forgets_topic_and_level():
    flow = playing()
    flow.finish()
    flow.change()
    assert flow.screen is Screen.MENU
    assert (flow.topic, flow.level) == (None, None)


def test_S14_AC4_quit_from_the_result_returns_to_the_intro():
    flow = playing()
    flow.finish()
    flow.exit()
    assert flow.screen is Screen.INTRO
    assert (flow.topic, flow.level) == (None, None)


def test_S14_the_player_can_go_round_again_after_changing_topic():
    flow = playing("cricket", Level.NOVICE)
    flow.finish()
    flow.change()
    flow.pick_topic("bollywood")
    flow.pick_level(Level.EXPERT)
    assert (flow.screen, flow.topic, flow.level) == (Screen.GAME, "bollywood", Level.EXPERT)


@pytest.mark.parametrize(
    "setup,action",
    [
        (lambda: Flow(), lambda f: f.finish()),  # on the intro
        (lambda: _on_menu(), lambda f: f.finish()),  # still choosing
        (lambda: playing(), lambda f: f.play_again()),  # still playing
        (lambda: playing(), lambda f: f.change()),
        (lambda: _on_result(), lambda f: f.finish()),  # already finished
        (lambda: _on_result(), lambda f: f.back()),  # no way back into a finished game
        (lambda: _on_result(), lambda f: f.open_help()),
        (lambda: _on_result(), lambda f: f.pick_topic("cricket")),
        (lambda: _on_result(), lambda f: f.pick_level(Level.NOVICE)),
        (lambda: _on_menu(), lambda f: f.play_again()),
        (lambda: _on_menu(), lambda f: f.change()),
    ],
)
def test_S14_moves_that_do_not_fit_are_refused_and_change_nothing(setup, action):
    flow = setup()
    before = (flow.screen, flow.topic, flow.level)
    with pytest.raises(FlowError):
        action(flow)
    assert (flow.screen, flow.topic, flow.level) == before


def _on_menu() -> Flow:
    flow = Flow()
    flow.start()
    return flow


def _on_result() -> Flow:
    flow = playing()
    flow.finish()
    return flow
