"""Retro artwork (U8): the dart target, clock, hint bulb and answer blocks as SVG text.

Pure Python with no Streamlit import (ADR 0002). Every function returns a self-contained SVG
string: no script, no links, no external files, and all text from callers is escaped.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from xml.sax.saxutils import escape

from hitwit.game import Block, is_letter

_NS = 'xmlns="http://www.w3.org/2000/svg"'

# Short descriptions of each picture, for screen readers. The SVG titles and the page's alt text
# both come from here. None of them may name a hidden letter.
TARGET_ALT = "A dart hitting a target"


def clock_alt(seconds_left: int) -> str:
    unit = "second" if seconds_left == 1 else "seconds"
    return f"{seconds_left} {unit} left"


def bulb_alt(lit: bool) -> str:
    return f"Hint bulb: {'on' if lit else 'off'}"


def blocks_alt(blocks: Sequence[Block]) -> str:
    total = sum(1 for b in blocks if is_letter(b.char))
    found = sum(1 for b in blocks if is_letter(b.char) and b.revealed)
    return f"{found} of {total} letters found"


# --- Dart target (S10-AC1) -------------------------------------------------

_RING_COLOURS = (
    "#1b1b1b", "#f2f2f2", "#1b1b1b", "#2a6fdb", "#2a6fdb",
    "#d62828", "#d62828", "#f7c600", "#f7c600", "#d62828",
)  # fmt: skip
_TARGET_CENTRE = (90, 90)
_OUTER_RADIUS = 80
_RING_STEP = 8


def target_svg() -> str:
    """A 3D dart target of ten concentric rings, hit in the bullseye by a flying arrow.

    The depth comes from layers, drawn back to front: a soft cast shadow, a thick wooden edge
    that peeks out down and to the right, the flat-coloured rings, a sheen and a gloss that
    light the board from the top left, and then the arrow with its own shading and shadow.
    """
    cx, cy = _TARGET_CENTRE
    rings = "".join(
        f'<circle class="ring" cx="{cx}" cy="{cy}" r="{_OUTER_RADIUS - i * _RING_STEP}" '
        f'fill="{colour}" stroke="#000000" stroke-width="1"/>'
        for i, colour in enumerate(_RING_COLOURS)
    )
    defs = (
        "<defs>"
        '<radialGradient id="hw-sheen" cx="0.3" cy="0.28" r="0.85">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity="0.42"/>'
        '<stop offset="0.5" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity="0.38"/>'
        "</radialGradient>"
        f'<linearGradient id="hw-shaft" gradientUnits="userSpaceOnUse" x1="0" y1="{cy - 3}" x2="0" y2="{cy + 3}">'
        '<stop offset="0" stop-color="#b08a5f"/><stop offset="0.5" stop-color="#6b4a2b"/>'
        '<stop offset="1" stop-color="#2f1f10"/></linearGradient>'
        f'<linearGradient id="hw-head" gradientUnits="userSpaceOnUse" x1="0" y1="{cy - 9}" x2="0" y2="{cy + 9}">'
        '<stop offset="0" stop-color="#f4f4f4"/><stop offset="1" stop-color="#8c8c8c"/></linearGradient>'
        '<filter id="hw-soft" filterUnits="userSpaceOnUse" x="-300" y="-50" width="1000" height="320">'
        '<feGaussianBlur stdDeviation="3"/></filter>'
        "</defs>"
    )
    board = (
        f'<circle class="shadow" cx="{cx + 13}" cy="{cy + 18}" r="{_OUTER_RADIUS}" fill="#000000" '
        'opacity="0.28" filter="url(#hw-soft)"/>'
        f'<circle class="edge" cx="{cx + 5}" cy="{cy + 6}" r="{_OUTER_RADIUS}" fill="#5b3a1e" '
        'stroke="#2e1d0e" stroke-width="2"/>'
        f"{rings}"
        f'<circle class="sheen" cx="{cx}" cy="{cy}" r="{_OUTER_RADIUS}" fill="url(#hw-sheen)"/>'
        f'<ellipse class="gloss" cx="{cx - 28}" cy="{cy - 38}" rx="30" ry="13" '
        f'transform="rotate(-35 {cx - 28} {cy - 38})" fill="#ffffff" opacity="0.18"/>'
    )
    tail = 320
    vane_top = f"{tail - 30},{cy - 2} {tail - 4},{cy - 2} {tail + 8},{cy - 14} {tail - 18},{cy - 14}"
    vane_bottom = f"{tail - 30},{cy + 2} {tail - 4},{cy + 2} {tail + 8},{cy + 14} {tail - 18},{cy + 14}"
    arrow = (
        '<g class="arrow">'
        '<animateTransform attributeName="transform" type="translate" '
        'from="230 0" to="0 0" dur="0.9s" fill="freeze"/>'
        f'<line class="arrow-shadow" x1="{tail}" y1="{cy + 9}" x2="{cx + 6}" y2="{cy + 9}" '
        'stroke="#000000" stroke-width="5" opacity="0.25" filter="url(#hw-soft)"/>'
        f'<polygon class="vane" points="{vane_top}" fill="#e23a3a"/>'
        f'<polygon class="vane" points="{vane_bottom}" fill="#a51f1f"/>'
        f'<line class="shaft" x1="{tail}" y1="{cy}" x2="{cx}" y2="{cy}" '
        'stroke="url(#hw-shaft)" stroke-width="5" stroke-linecap="round"/>'
        f'<line class="shaft-shine" x1="{tail - 6}" y1="{cy - 1.4}" x2="{cx + 24}" y2="{cy - 1.4}" '
        'stroke="#ffffff" stroke-width="1.2" opacity="0.5" stroke-linecap="round"/>'
        f'<polygon class="arrowhead" points="{cx},{cy} {cx + 22},{cy - 9} {cx + 22},{cy + 9}" '
        'fill="url(#hw-head)"/>'
        f'<polygon class="arrowhead-shade" points="{cx},{cy} {cx + 22},{cy} {cx + 22},{cy + 9}" '
        'fill="#000000" opacity="0.28"/>'
        + "".join(
            f'<line class="feather" x1="{x}" y1="{cy}" x2="{x + 12}" y2="{cy + dy}" '
            'stroke="#ffffff" stroke-width="1" opacity="0.35"/>'
            for x in (tail - 10, tail)
            for dy in (-11, 11)
        )
        + "</g>"
    )
    return (
        f'<svg {_NS} viewBox="0 0 340 200" role="img">'
        f"<title>{TARGET_ALT}</title>"
        f"{defs}{board}{arrow}</svg>"
    )


# --- Clock with a pendulum (S13-AC1) ---------------------------------------

_FULL_TURN = 360
_CLOCK_CENTRE = (60, 80)
_HAND_LENGTH = 32
_FACE_RADIUS = 44
_TICK_INNER, _TICK_OUTER = 36, 42
_HOURS_ON_A_FACE = 12


def clock_hand_angle(seconds_left: int, clock_seconds: int) -> float:
    """Degrees clockwise from 12 o'clock: 0 at full time, a full turn when time is up."""
    if clock_seconds <= 0:
        raise ValueError("clock_seconds must be above 0")
    gone = (clock_seconds - seconds_left) / clock_seconds
    return _FULL_TURN * min(1.0, max(0.0, gone))


def _on_clock(angle: float, radius: float) -> tuple[float, float]:
    cx, cy = _CLOCK_CENTRE
    radians = math.radians(angle)
    return cx + radius * math.sin(radians), cy - radius * math.cos(radians)


def clock_svg(seconds_left: int, clock_seconds: int) -> str:
    """A clock under a small roof. The hand sweeps clockwise as the time runs down."""
    angle = clock_hand_angle(seconds_left, clock_seconds)
    cx, cy = _CLOCK_CENTRE
    hand_x, hand_y = _on_clock(angle, _HAND_LENGTH)
    ticks = "".join(
        '<line class="tick" x1="{:.3f}" y1="{:.3f}" x2="{:.3f}" y2="{:.3f}" '
        'stroke="#333333" stroke-width="2"/>'.format(
            *_on_clock(hour * _FULL_TURN / _HOURS_ON_A_FACE, _TICK_INNER),
            *_on_clock(hour * _FULL_TURN / _HOURS_ON_A_FACE, _TICK_OUTER),
        )
        for hour in range(_HOURS_ON_A_FACE)
    )
    return (
        f'<svg {_NS} viewBox="0 0 120 230" role="img">'
        f"<title>{clock_alt(seconds_left)}</title>"
        '<polygon class="roof" points="8,42 60,4 112,42" fill="#2b2b2b"/>'
        f'<circle class="face" cx="{cx}" cy="{cy}" r="{_FACE_RADIUS}" fill="#fafafa" '
        'stroke="#333333" stroke-width="3"/>'
        f"{ticks}"
        f'<line class="hand" x1="{cx}" y1="{cy}" x2="{hand_x:.3f}" y2="{hand_y:.3f}" '
        'stroke="#d62828" stroke-width="4" stroke-linecap="round"/>'
        f'<circle class="hub" cx="{cx}" cy="{cy}" r="4" fill="#333333"/>'
        '<rect x="22" y="130" width="76" height="22" fill="#fafafa" stroke="#333333" stroke-width="2"/>'
        '<text x="60" y="146" text-anchor="middle" font-family="monospace" font-size="14" '
        'letter-spacing="4" fill="#333333">TIME</text>'
        '<g class="pendulum">'
        '<animateTransform attributeName="transform" type="rotate" '
        'values="-10 60 152;10 60 152;-10 60 152" dur="2s" repeatCount="indefinite"/>'
        '<line class="pendulum-rod" x1="60" y1="152" x2="60" y2="200" stroke="#333333" '
        'stroke-width="3"/>'
        '<circle class="pendulum-bob" cx="60" cy="210" r="11" fill="#c9a227" '
        'stroke="#333333" stroke-width="2"/>'
        "</g></svg>"
    )


# --- Hint bulb (S13-AC4) ---------------------------------------------------


def bulb_svg(lit: bool) -> str:
    """The hint bulb. It glows once a hint has been shown."""
    glow = (
        '<circle class="glow" cx="50" cy="48" r="46" fill="#fff3a0" opacity="0.6"/>' if lit else ""
    )
    state = "lit" if lit else "unlit"
    colour = "#ffd400" if lit else "#bdbdbd"
    return (
        f'<svg {_NS} viewBox="0 0 100 140" role="img">'
        f"<title>{bulb_alt(lit)}</title>"
        f"{glow}"
        f'<circle class="bulb {state}" cx="50" cy="48" r="30" fill="{colour}" '
        'stroke="#333333" stroke-width="3"/>'
        '<rect class="base" x="38" y="76" width="24" height="22" fill="#7a7a7a" '
        'stroke="#333333" stroke-width="2"/>'
        '<line x1="38" y1="84" x2="62" y2="84" stroke="#333333" stroke-width="2"/>'
        '<line x1="38" y1="91" x2="62" y2="91" stroke="#333333" stroke-width="2"/>'
        '<text x="50" y="125" text-anchor="middle" font-family="monospace" font-size="16" '
        'letter-spacing="3" fill="#333333">HINTS</text>'
        "</svg>"
    )


# --- Answer blocks (S13-AC1, S13-AC6, S13-AC7) -----------------------------

_BLOCK_WIDTH = 30
_BLOCK_HEIGHT = 36
_BLOCK_GAP = 6
_MARK_WIDTH = 18
_SPACE_WIDTH = 18
_PADDING = 4
_LINE_GAP = 8

# The widest a line of blocks may be, in the SVG's own units. It holds nine letters, so every
# word of the answers fits whole except the very longest, which are split.
MAX_LINE_WIDTH = 340

_SPACE = Block(" ", True)


def _advance(char: str) -> int:
    """How far the next block starts after this character."""
    if is_letter(char):
        return _BLOCK_WIDTH + _BLOCK_GAP
    if char.isspace():
        return _SPACE_WIDTH
    return _MARK_WIDTH + _BLOCK_GAP


def _line_width(line: Sequence[Block]) -> int:
    """The width of one line of blocks, without padding."""
    return sum(_advance(b.char) for b in line) - _BLOCK_GAP if line else 0


def _pieces(blocks: Sequence[Block]) -> list[tuple[list[Block], bool]]:
    """Cut an answer into words, and into fragments that end in a hyphen.

    Each piece comes with whether a space came before it. Spaces are dropped here and put
    back, one at a time, only between two pieces on the same line.
    """
    pieces: list[tuple[list[Block], bool]] = []
    current: list[Block] = []
    space_before = False
    pending_space = False
    for block in blocks:
        if block.char.isspace():
            if current:
                pieces.append((current, space_before))
                current = []
            pending_space = True
            continue
        if not current:
            space_before = pending_space and bool(pieces)
            pending_space = False
        current.append(block)
        if block.char == "-":
            pieces.append((current, space_before))
            current, space_before, pending_space = [], False, False
    if current:
        pieces.append((current, space_before))
    return pieces


def _split_to_fit(piece: list[Block]) -> list[list[Block]]:
    """Split a piece that is wider than a line into chunks that each fit."""
    chunks: list[list[Block]] = []
    current: list[Block] = []
    for block in piece:
        if current and _line_width(current + [block]) > MAX_LINE_WIDTH:
            chunks.append(current)
            current = []
        current.append(block)
    chunks.append(current)
    return chunks


def wrap_blocks(blocks: Sequence[Block]) -> list[list[Block]]:
    """Break an answer into lines no wider than MAX_LINE_WIDTH.

    Lines break at spaces, and after a hyphen. A word that is wider than a line is split.
    No line starts or ends with a space, and every character stays in order.
    """
    lines: list[list[Block]] = []
    current: list[Block] = []
    for piece, space_before in _pieces(blocks):
        for index, chunk in enumerate(_split_to_fit(piece)):
            joined_by_space = space_before and index == 0 and bool(current)
            candidate = current + ([_SPACE] if joined_by_space else []) + chunk
            if current and _line_width(candidate) > MAX_LINE_WIDTH:
                lines.append(current)
                current = list(chunk)
            else:
                current = candidate
    if current:
        lines.append(current)
    return lines


def blocks_width(blocks: Sequence[Block]) -> int:
    """The natural width of the answer picture: its widest line plus padding."""
    lines = wrap_blocks(blocks)
    widest = max((_line_width(line) for line in lines), default=0)
    return widest + 2 * _PADDING


def blocks_svg(blocks: Sequence[Block]) -> str:
    """One block for each letter of the answer, with spaces as gaps and punctuation shown.

    A long answer wraps onto several lines, each centred. A hidden letter is an empty block:
    its character never appears in the SVG.
    """
    lines = wrap_blocks(blocks)
    width = blocks_width(blocks)
    inner = width - 2 * _PADDING
    parts: list[str] = []
    for row, line in enumerate(lines):
        top = _PADDING + row * (_BLOCK_HEIGHT + _LINE_GAP)
        base = top + _BLOCK_HEIGHT - 9
        cursor = _PADDING + (inner - _line_width(line)) / 2
        for block in line:
            if is_letter(block.char):
                state = "revealed" if block.revealed else "hidden"
                fill = "#f2f2f2" if block.revealed else "#2b2b2b"
                parts.append(
                    f'<rect class="block {state}" x="{cursor:g}" y="{top}" '
                    f'width="{_BLOCK_WIDTH}" height="{_BLOCK_HEIGHT}" rx="3" fill="{fill}" '
                    'stroke="#000000" stroke-width="2"/>'
                )
                if block.revealed:
                    parts.append(
                        f'<text class="letter" x="{cursor + _BLOCK_WIDTH / 2:g}" y="{base}" '
                        'text-anchor="middle" font-family="monospace" font-size="24" '
                        f'fill="#1b1b1b">{escape(block.char)}</text>'
                    )
            elif not block.char.isspace():
                parts.append(
                    f'<text class="mark" x="{cursor + _MARK_WIDTH / 2:g}" y="{base}" '
                    'text-anchor="middle" font-family="monospace" font-size="24" '
                    f'fill="#1b1b1b">{escape(block.char)}</text>'
                )
            cursor += _advance(block.char)
    rows = max(1, len(lines))
    height = rows * _BLOCK_HEIGHT + (rows - 1) * _LINE_GAP + 2 * _PADDING
    return (
        f'<svg {_NS} viewBox="0 0 {width} {height}" role="img">'
        f"<title>{blocks_alt(blocks)}</title>" + "".join(parts) + "</svg>"
    )
