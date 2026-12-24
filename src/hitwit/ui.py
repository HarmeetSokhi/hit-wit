"""Streamlit pages for U6: Intro, Main Menu, Level, Help (and a Game placeholder until U7).

This is the only module that imports Streamlit. It draws what the Flow says and nothing more
(ADR 0002): all navigation rules live in hitwit.flow, and all help numbers in hitwit.helptext.
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from hitwit.art import target_svg
from hitwit.flow import MENU_ITEMS, Flow, MenuItem, Screen
from hitwit.game import Level
from hitwit.helptext import help_sections
from hitwit.settings import Settings, load_settings

ROOT = Path(__file__).resolve().parents[2]


@st.cache_resource
def _settings() -> Settings:
    return load_settings(ROOT / "settings.toml")


def _flow() -> Flow:
    if "flow" not in st.session_state:
        st.session_state["flow"] = Flow()
    return st.session_state["flow"]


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


def _game_placeholder(flow: Flow) -> None:
    # The real game screen is unit U7.
    level = flow.level.value.title() if flow.level else ""
    st.header(f"{_label_for(flow.topic or '')} - {level}")
    st.caption("The game screen is coming in the next unit.")
    st.button("Exit", key="exit", on_click=flow.exit)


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
    Screen.GAME: _game_placeholder,
    Screen.HELP: _help,
}


def run() -> None:
    st.set_page_config(page_title="HIT WIT", layout="centered")
    flow = _flow()
    _PAGES[flow.screen](flow)
