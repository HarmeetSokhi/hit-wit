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
from hitwit.art import (
    TARGET_ALT,
    blocks_alt,
    blocks_svg,
    blocks_width,
    bulb_alt,
    bulb_svg,
    clock_alt,
    clock_svg,
    target_svg,
)
from hitwit.flow import (
    MENU_ITEMS,
    Flow,
    FlowError,
    MenuItem,
    Screen,
    playable_topic_keys,
    topic_title,
)
from hitwit.game import Block, Game, Level, Result
from hitwit.helptext import help_sections
from hitwit.session import GameSession
from hitwit.share import share_text
from hitwit.settings import Settings, load_settings
from hitwit.words import Topic, load_all_topics

ROOT = Path(__file__).resolve().parents[2]
_LETTER_MIN_WIDTH = 56  # pixels: the grid fits as many letters as this allows in each row
_CLOCK_REFRESH_SECONDS = 1
_INTRO_PICTURE_WIDTH = 440  # pixels: the target and arrow on the first screen
_START_BUTTON_WIDTH = 220  # pixels
_PROMISE_WIDTH = 480  # pixels: narrow enough for the promise to break into even lines
_BLOCKS_SCALE = 1.5  # answer blocks are drawn this much bigger than their natural size
_PICTURE_WIDTH = 100  # pixels: the bulb and the clock
_RESULT_BUTTON_MIN_WIDTH = 170  # pixels: wide enough for 'Change topic or level'
_STATUS_MIN_WIDTH = 140  # pixels: the bulb and the clock stay side by side down to a phone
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
    """The topic's full name for headings, scores and the share line."""
    try:
        return topic_title(key)
    except FlowError:
        return key


def _answer_picture(blocks: list[Block]) -> None:
    """The answer blocks at a sensible size: not blown up to fill a wide screen."""
    st.image(
        blocks_svg(blocks),
        width=round(blocks_width(blocks) * _BLOCKS_SCALE),
        alt=blocks_alt(blocks),
    )


def _intro(flow: Flow) -> None:
    """The first screen: the title, the target, a one-line promise and one clear Start button."""
    with st.container(horizontal_alignment="center"):
        st.title("HIT WIT", text_alignment="center")
        st.image(target_svg(), width=_INTRO_PICTURE_WIDTH, alt=TARGET_ALT)
        st.subheader(
            # The no-break space keeps "run out." together on one line.
            "Guess the :blue[hidden word] before your :red[hits] or your :orange[time] run\u00a0out.",
            text_alignment="center",
            width=_PROMISE_WIDTH,
        )
        st.caption(
            f"{len(playable_topic_keys())} topics \u00b7 {len(Level)} levels",
            text_alignment="center",
        )
        st.button(
            "Start",
            key="start",
            type="primary",
            icon=":material/play_arrow:",
            width=_START_BUTTON_WIDTH,
            on_click=flow.start,
        )


_TILE_MIN_WIDTH = 150  # pixels: tiles reflow from one column on a phone to several on a laptop
_OTHER_TOPICS_HEADING = "More topics"
_TOPIC_ICONS = {
    "serials": ":material/tv:",
    "ads_india": ":material/campaign:",
    "ads_australia": ":material/sell:",
    "ads_international": ":material/public:",
    "cricket": ":material/sports_cricket:",
    "players": ":material/person:",
    "cricket_international": ":material/stadium:",
    "hollywood": ":material/movie:",
    "bollywood": ":material/music_note:",
    "miscellaneous": ":material/category:",
    "computers": ":material/computer:",
    "science": ":material/science:",
}


def _tile(label: str, key: str, icon: str, on_click, args=()) -> None:
    """A full-width tile button: native Streamlit only, no custom CSS (ADR 0008)."""
    st.button(label, key=key, icon=icon, width="stretch", on_click=on_click, args=args)


def _topic_tile(flow: Flow, item: MenuItem) -> None:
    _tile(item.label, f"topic_{item.key}", _TOPIC_ICONS[item.key], flow.pick_topic, (item.key,))


def _tile_grid(flow: Flow, items: tuple[MenuItem, ...]) -> None:
    with st.grid("auto", min_column_width=_TILE_MIN_WIDTH, gap="small"):
        for item in items:
            _topic_tile(flow, item)


def _group(flow: Flow, heading: str, items: tuple[MenuItem, ...]) -> None:
    """One bordered group. Plain topics sit in a grid. A section inside it gets its own small heading."""
    with st.container(border=True):
        st.subheader(heading)
        plain: list[MenuItem] = []
        for item in items:
            if not item.children:
                plain.append(item)
                continue
            if plain:
                _tile_grid(flow, tuple(plain))
                plain = []
            st.markdown(f"#### {item.label}")
            _tile_grid(flow, item.children)
        if plain:
            _tile_grid(flow, tuple(plain))


def _menu(flow: Flow) -> None:
    st.header("Main menu")
    for item in MENU_ITEMS:
        if item.children:
            _group(flow, item.label, item.children)
    loose = tuple(item for item in MENU_ITEMS if not item.children)
    if loose:
        _group(flow, _OTHER_TOPICS_HEADING, loose)
    with st.container(horizontal=True):
        st.button("Help", key="help", type="tertiary", icon=":material/help:", on_click=flow.open_help)
        st.button("Exit", key="exit", type="tertiary", icon=":material/logout:", on_click=flow.exit)


def _level(flow: Flow) -> None:
    st.header("Choose your level")
    st.subheader(f"Topic: {_label_for(flow.topic or '')}")
    with st.grid("auto", min_column_width=_TILE_MIN_WIDTH, gap="small"):
        _tile("Novice", "level_novice", ":material/school:", flow.pick_level, (Level.NOVICE,))
        _tile("Expert", "level_expert", ":material/bolt:", flow.pick_level, (Level.EXPERT,))
    st.button("Back", key="back", type="tertiary", icon=":material/arrow_back:", on_click=flow.back)


@st.fragment(run_every=_CLOCK_REFRESH_SECONDS)
def _clock_panel(flow: Flow) -> None:
    """The clock. It redraws every second by itself and ends the game when time runs out."""
    game = st.session_state["game"]
    game.check_time()
    if game.result is not None and flow.screen is Screen.GAME:
        flow.finish()
        st.rerun()
    seconds = game.seconds_left
    st.image(
        clock_svg(seconds, _settings().clock_seconds),
        width=_PICTURE_WIDTH,
        alt=clock_alt(seconds),
    )
    unit = "second" if seconds == 1 else "seconds"
    st.markdown(f"**Time left: {seconds} {unit}**")


def _alphabet_box(flow: Flow, game: Game, box: AlphabetBox) -> None:
    choices = box.choices(game.guessed)

    def letter_button(choice, stretch: bool) -> None:
        st.button(
            choice.letter,
            key=f"letter_{choice.letter}",
            disabled=choice.guessed,
            width="stretch" if stretch else "content",
            on_click=_on_guess,
            args=(flow, choice.letter),
        )

    if flow.level is Level.NOVICE:
        # A grid reflows to the screen width. Columns would stack into one long column on a phone.
        with st.grid("auto", min_column_width=_LETTER_MIN_WIDTH, gap="xsmall"):
            for choice in choices:
                letter_button(choice, stretch=True)
        return
    with st.container(horizontal=True, wrap=False, gap="xsmall"):
        st.button(
            "",
            key="scroll_left",
            icon=":material/chevron_left:",
            help="Scroll letters left",
            disabled=not box.can_scroll_left,
            on_click=box.scroll_left,
        )
        for choice in choices:
            letter_button(choice, stretch=False)
        st.button(
            "",
            key="scroll_right",
            icon=":material/chevron_right:",
            help="Scroll letters right",
            disabled=not box.can_scroll_right,
            on_click=box.scroll_right,
        )


def _game(flow: Flow) -> None:
    game = st.session_state["game"]
    box = st.session_state["box"]
    settings = _settings()
    level = flow.level.value.title() if flow.level else ""
    st.header(f"{_label_for(flow.topic or '')} - {level}")
    _answer_picture(list(game.blocks))

    with st.container(horizontal=True):
        st.metric("Correct", game.correct)
        st.metric("Miss", game.miss)
        st.metric("Hits left", game.hits_left)

    # The hint bulb and the clock sit side by side, even on a phone (columns would stack).
    status = st.grid("auto", min_column_width=_STATUS_MIN_WIDTH, gap="small")
    with status.cell():
        lit = game.hints_used > 0
        st.image(bulb_svg(lit), width=_PICTURE_WIDTH, alt=bulb_alt(lit))
        st.button(
            f"Hint (costs {settings.hint_cost} points)",
            key="hint",
            disabled=game.hints_left == 0,
            on_click=_on_hint,
            args=(flow,),
        )
    with status.cell():
        _clock_panel(flow)

    for hint in game.hints_shown:
        st.info(hint)
    _alphabet_box(flow, game, box)
    st.button("Exit", key="exit", on_click=_quit, args=(flow,))


def _result(flow: Flow) -> None:
    game = st.session_state["game"]
    session = _session()
    new_best = session.record(game)  # asking again about the same game gives the same answer
    label = _label_for(flow.topic or "")
    level_name = flow.level.value.title() if flow.level else ""

    st.header(_RESULT_MESSAGES[game.result])
    _answer_picture([Block(ch, True) for ch in game.answer])
    st.markdown(f"The answer was: **{game.answer}**")
    st.subheader(f"SCORE: {game.score}")
    st.caption(f"Out of {game.max_score} possible")
    if new_best:
        st.success("New best!", icon=":material/emoji_events:")
    best = session.best(flow.topic, flow.level)
    if best is not None:
        st.caption(f"Best on {label}, {level_name}: {best}")
    if game.result is Result.SOLVED:
        st.caption("Copy this to share your score:")
        st.code(share_text(label, flow.level, game.score), language=None, wrap_lines=True)

    with st.grid("auto", min_column_width=_RESULT_BUTTON_MIN_WIDTH, gap="small"):
        st.button("Play again", key="play_again", width="stretch", on_click=_play_again, args=(flow,))
        st.button(
            "Change topic or level", key="change", width="stretch", on_click=_change, args=(flow,)
        )
        st.button("Quit", key="quit", width="stretch", on_click=_quit, args=(flow,))


def _help(flow: Flow) -> None:
    st.header("Help")
    for section in help_sections(_settings()):
        st.subheader(section.title)
        st.markdown("\n".join(f"- {line}" for line in section.lines))
    st.button("Back", key="back", type="tertiary", icon=":material/arrow_back:", on_click=flow.back)


_PAGES = {
    Screen.INTRO: _intro,
    Screen.MENU: _menu,
    Screen.LEVEL: _level,
    Screen.GAME: _game,
    Screen.RESULT: _result,
    Screen.HELP: _help,
}


def run() -> None:
    st.set_page_config(page_title="HIT WIT", page_icon=":material/target:", layout="centered")
    flow = _flow()
    if flow.screen is Screen.GAME:
        game = _current_game(flow)
        game.check_time()  # time may have run out while nobody clicked
        if game.result is not None:
            flow.finish()
    _PAGES[flow.screen](flow)
