"""Streamlit pages: Intro, Main Menu, Level, Help, Game and Result (U6, U7).

This is the only module that imports Streamlit. It draws what the Flow and the Game say and
nothing more (ADR 0002): navigation rules live in hitwit.flow, game rules in hitwit.game,
and all help numbers in hitwit.helptext.
"""
from __future__ import annotations

import time
from pathlib import Path

import streamlit as st

from hitwit.alphabet import AlphabetBox
from hitwit.art import blocks_svg, bulb_svg, clock_svg, target_svg
from hitwit.flow import MENU_ITEMS, Flow, MenuItem, Screen
from hitwit.game import Block, Game, Level, Result
from hitwit.helptext import help_sections
from hitwit.session import GameSession
from hitwit.settings import Settings, load_settings
from hitwit.words import Topic, load_all_topics

ROOT = Path(__file__).resolve().parents[2]
_NOVICE_LETTERS_PER_ROW = 7
_CLOCK_REFRESH_SECONDS = 1
_CLOCK_PICTURE_WIDTH = 110
_RESULT_MESSAGES = {
    Result.SOLVED: "YOU DID IT",
    Result.HITS_OVER: "HITS OVER",
    Result.TIME_OVER: "TIME OVER",
}


def _now() -> float:
    """The current time. Tests replace this with a fake clock."""
    return time.time()


@st.cache_resource
def _settings() -> Settings:
    return load_settings(ROOT / "settings.toml")


@st.cache_resource
def _load_topics() -> dict[str, Topic]:
    return load_all_topics(ROOT / "data" / "words")


def _flow() -> Flow:
    if "flow" not in st.session_state:
        st.session_state["flow"] = Flow()
    return st.session_state["flow"]


def _session() -> GameSession:
    if "session" not in st.session_state:
        st.session_state["session"] = GameSession(
            _settings(), _load_topics(), clock=lambda: _now()
        )
    return st.session_state["session"]


def _current_game(flow: Flow) -> Game:
    """The game being played. A new one starts the first time the Game screen needs it."""
    if st.session_state.get("game") is None:
        st.session_state["game"] = _session().new_game(flow.topic, flow.level)
        st.session_state["box"] = AlphabetBox(flow.level, _settings())
    return st.session_state["game"]


def _forget_game() -> None:
    st.session_state["game"] = None
    st.session_state["box"] = None


def _finish_if_over(flow: Flow) -> None:
    game = st.session_state.get("game")
    if game is not None and game.result is not None and flow.screen is Screen.GAME:
        flow.finish()


def _on_guess(flow: Flow, letter: str) -> None:
    st.session_state["game"].guess(letter)
    _finish_if_over(flow)


def _on_hint(flow: Flow) -> None:
    st.session_state["game"].use_hint()
    _finish_if_over(flow)


def _play_again(flow: Flow) -> None:
    _forget_game()
    flow.play_again()


def _change(flow: Flow) -> None:
    _forget_game()
    flow.change()


def _quit(flow: Flow) -> None:
    _forget_game()
    flow.exit()


def _label_for(key: str) -> str:
    for item in MENU_ITEMS:
        for leaf in item.children or (item,):
            if leaf.key == key:
                return leaf.label
    return key


def _intro(flow: Flow) -> None:
    st.title("HIT WIT")
    st.image(target_svg(), width="stretch")
    st.caption("A word puzzle across different fields of interest.")
    st.button("Start", key="start", on_click=flow.start)


def _topic_button(flow: Flow, item: MenuItem) -> None:
    st.button(item.label, key=f"topic_{item.key}", on_click=flow.pick_topic, args=(item.key,))


def _menu(flow: Flow) -> None:
    st.header("Main Menu")
    for item in MENU_ITEMS:
        if item.children:
            st.subheader(item.label)
            columns = st.columns(len(item.children))
            for column, child in zip(columns, item.children):
                with column:
                    _topic_button(flow, child)
        else:
            _topic_button(flow, item)
    st.divider()
    left, right = st.columns(2)
    with left:
        st.button("Help", key="help", on_click=flow.open_help)
    with right:
        st.button("Exit", key="exit", on_click=flow.exit)


def _level(flow: Flow) -> None:
    st.header("Choose your level")
    st.subheader(f"Topic: {_label_for(flow.topic or '')}")
    novice, expert = st.columns(2)
    with novice:
        st.button("Novice", key="level_novice", on_click=flow.pick_level, args=(Level.NOVICE,))
    with expert:
        st.button("Expert", key="level_expert", on_click=flow.pick_level, args=(Level.EXPERT,))
    st.button("Back", key="back", on_click=flow.back)


@st.fragment(run_every=_CLOCK_REFRESH_SECONDS)
def _clock_panel(flow: Flow) -> None:
    """The clock. It redraws every second by itself and ends the game when time runs out."""
    game = st.session_state["game"]
    game.check_time()
    if game.result is not None and flow.screen is Screen.GAME:
        flow.finish()
        st.rerun()
    seconds = game.seconds_left
    st.image(clock_svg(seconds, _settings().clock_seconds), width=_CLOCK_PICTURE_WIDTH)
    unit = "second" if seconds == 1 else "seconds"
    st.markdown(f"**Time left: {seconds} {unit}**")


def _alphabet_box(flow: Flow, game: Game, box: AlphabetBox) -> None:
    choices = box.choices(game.guessed)

    def letter_button(choice) -> None:
        st.button(
            choice.letter,
            key=f"letter_{choice.letter}",
            disabled=choice.guessed,
            on_click=_on_guess,
            args=(flow, choice.letter),
        )

    if flow.level is Level.NOVICE:
        for start in range(0, len(choices), _NOVICE_LETTERS_PER_ROW):
            row = choices[start : start + _NOVICE_LETTERS_PER_ROW]
            for column, choice in zip(st.columns(_NOVICE_LETTERS_PER_ROW), row):
                with column:
                    letter_button(choice)
        return
    columns = st.columns(len(choices) + 2)
    with columns[0]:
        st.button("\u2039", key="scroll_left", disabled=not box.can_scroll_left, on_click=box.scroll_left)
    for column, choice in zip(columns[1:-1], choices):
        with column:
            letter_button(choice)
    with columns[-1]:
        st.button("\u203a", key="scroll_right", disabled=not box.can_scroll_right, on_click=box.scroll_right)


def _game(flow: Flow) -> None:
    game = st.session_state["game"]
    box = st.session_state["box"]
    settings = _settings()
    level = flow.level.value.title() if flow.level else ""
    st.header(f"{_label_for(flow.topic or '')} - {level}")
    st.image(blocks_svg(game.blocks), width="stretch")

    bulb, counters, clock = st.columns(3)
    with bulb:
        st.image(bulb_svg(lit=game.hints_used > 0), width=_CLOCK_PICTURE_WIDTH)
        st.button(
            f"Hint (costs {settings.hint_cost} points)",
            key="hint",
            disabled=game.hints_left == 0,
            on_click=_on_hint,
            args=(flow,),
        )
    with counters:
        st.metric("Correct", game.correct)
        st.metric("Miss", game.miss)
        st.metric("Hits left", game.hits_left)
    with clock:
        _clock_panel(flow)

    for hint in game.hints_shown:
        st.info(hint)
    _alphabet_box(flow, game, box)
    st.button("Exit", key="exit", on_click=_quit, args=(flow,))


def _result(flow: Flow) -> None:
    game = st.session_state["game"]
    st.header(_RESULT_MESSAGES[game.result])
    st.image(blocks_svg([Block(ch, True) for ch in game.answer]), width="stretch")
    st.markdown(f"The answer was: **{game.answer}**")
    st.subheader(f"SCORE: {game.score}")
    again, change, leave = st.columns(3)
    with again:
        st.button("Play again", key="play_again", on_click=_play_again, args=(flow,))
    with change:
        st.button("Change topic or level", key="change", on_click=_change, args=(flow,))
    with leave:
        st.button("Quit", key="quit", on_click=_quit, args=(flow,))


def _help(flow: Flow) -> None:
    st.header("Help")
    for section in help_sections(_settings()):
        st.subheader(section.title)
        st.markdown("\n".join(f"- {line}" for line in section.lines))
    st.button("Back", key="back", on_click=flow.back)


_PAGES = {
    Screen.INTRO: _intro,
    Screen.MENU: _menu,
    Screen.LEVEL: _level,
    Screen.GAME: _game,
    Screen.RESULT: _result,
    Screen.HELP: _help,
}


def run() -> None:
    st.set_page_config(page_title="HIT WIT", layout="centered")
    flow = _flow()
    if flow.screen is Screen.GAME:
        game = _current_game(flow)
        game.check_time()  # time may have run out while nobody clicked
        if game.result is not None:
            flow.finish()
    _PAGES[flow.screen](flow)
