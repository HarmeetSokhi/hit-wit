"""Screen navigation (U6): which screen is showing, and which topic and level are chosen.

Pure Python with no Streamlit import (ADR 0002). The Streamlit pages only draw what the Flow says.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from hitwit.game import Level


class Screen(Enum):
    INTRO = "intro"
    MENU = "menu"
    LEVEL = "level"
    GAME = "game"
    RESULT = "result"
    HELP = "help"


class FlowError(ValueError):
    """A move that does not fit the current screen, or an unknown topic."""


@dataclass(frozen=True)
class MenuItem:
    key: str  # for a playable topic, this is the word file name without ".json"
    label: str  # what the tile says, which may be short, such as "India"
    children: tuple[MenuItem, ...] = ()
    title: str | None = None  # the topic's full name, such as "Indian ads"; defaults to the label

    @property
    def full_title(self) -> str:
        return self.title or self.label


MENU_ITEMS: tuple[MenuItem, ...] = (
    MenuItem(
        "entertainment",
        "Entertainment",
        (
            MenuItem("serials", "Serials"),
            MenuItem(
                "advertisements",
                "Advertisements",
                (
                    MenuItem("ads_india", "India", title="Indian ads"),
                    MenuItem("ads_australia", "Australia", title="Australian ads"),
                    MenuItem("ads_international", "International", title="International ads"),
                ),
            ),
            MenuItem(
                "cricket_group",
                "Cricket",
                (
                    MenuItem("cricket", "Terms", title="Cricket terms"),
                    MenuItem("players", "Players", title="Cricket players"),
                    MenuItem("cricket_international", "International", title="International cricket"),
                ),
            ),
        ),
    ),
    MenuItem("miscellaneous", "Miscellaneous"),
    MenuItem("computers", "Computers"),
    MenuItem("science", "Science"),
    MenuItem(
        "movies",
        "Movies",
        (
            MenuItem("hollywood", "Hollywood"),
            MenuItem("bollywood", "Bollywood"),
        ),
    ),
)


def _leaves(items: tuple[MenuItem, ...]) -> list[MenuItem]:
    """Every playable entry in menu order: the items that hold no further items."""
    found: list[MenuItem] = []
    for item in items:
        found.extend(_leaves(item.children) if item.children else [item])
    return found


def playable_topic_keys() -> tuple[str, ...]:
    """Keys of every topic the player can pick."""
    return tuple(leaf.key for leaf in _leaves(MENU_ITEMS))


def topic_title(key: str) -> str:
    """The full name of a playable topic, such as "Indian ads"."""
    for leaf in _leaves(MENU_ITEMS):
        if leaf.key == key:
            return leaf.full_title
    raise FlowError(f"'{key}' is not a playable topic")


class Flow:
    def __init__(self) -> None:
        self.screen = Screen.INTRO
        self.topic: str | None = None
        self.level: Level | None = None

    def start(self) -> None:
        self._require(Screen.INTRO, "start")
        self.screen = Screen.MENU

    def pick_topic(self, key: str) -> None:
        self._require(Screen.MENU, "pick a topic")
        if key not in playable_topic_keys():
            raise FlowError(f"'{key}' is not a playable topic")
        self.topic = key
        self.screen = Screen.LEVEL

    def pick_level(self, level: Level) -> None:
        self._require(Screen.LEVEL, "pick a level")
        self.level = level
        self.screen = Screen.GAME

    def finish(self) -> None:
        """The game has ended (solved, out of hits, or out of time): show the result."""
        self._require(Screen.GAME, "finish a game")
        self.screen = Screen.RESULT

    def play_again(self) -> None:
        """Another game with the same topic and level."""
        self._require(Screen.RESULT, "play again")
        self.screen = Screen.GAME

    def change(self) -> None:
        """Pick a different topic or level: back to the menu."""
        self._require(Screen.RESULT, "change topic or level")
        self.topic = None
        self.level = None
        self.screen = Screen.MENU

    def open_help(self) -> None:
        self._require(Screen.MENU, "open Help")
        self.screen = Screen.HELP

    def back(self) -> None:
        if self.screen is Screen.HELP:
            self.screen = Screen.MENU
        elif self.screen is Screen.LEVEL:
            self.topic = None
            self.screen = Screen.MENU
        else:
            raise FlowError(f"Cannot go back from the {self.screen.value} screen")

    def exit(self) -> None:
        """Back to the Intro. Clears the topic, the level and any game in progress."""
        self.screen = Screen.INTRO
        self.topic = None
        self.level = None

    def _require(self, screen: Screen, action: str) -> None:
        if self.screen is not screen:
            raise FlowError(f"Cannot {action} on the {self.screen.value} screen")
