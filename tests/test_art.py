"""U8 artwork. Seam: pure functions in hitwit.art that return SVG text. No Streamlit involved."""
import re
import xml.etree.ElementTree as ET

import pytest

import math

from hitwit.art import blocks_svg, bulb_svg, clock_hand_angle, clock_svg, target_svg
from hitwit.game import Block

SVG_NS = "{http://www.w3.org/2000/svg}"


def parse(svg: str) -> ET.Element:
    root = ET.fromstring(svg)  # raises if the SVG is not well-formed
    assert root.tag == f"{SVG_NS}svg"
    return root


def find_all(root: ET.Element, tag: str, css_class: str | None = None) -> list[ET.Element]:
    found = root.findall(f".//{SVG_NS}{tag}")
    if css_class is None:
        return found
    return [e for e in found if css_class in (e.get("class") or "").split()]


def assert_safe(svg: str) -> None:
    """No script, no event handlers, no links, no external references."""
    lowered = svg.lower()
    assert "<script" not in lowered
    assert "javascript:" not in lowered
    assert "href" not in lowered
    assert "<foreignobject" not in lowered
    assert "<image" not in lowered
    assert "http://" not in svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert "https://" not in svg
    assert not re.search(r"\son[a-z]+\s*=", lowered)


# --- Slice 1: the dart target and arrow (S10-AC1) --------------------------


def test_S10_AC1_the_target_is_well_formed_safe_svg_with_a_view_box():
    svg = target_svg()
    root = parse(svg)
    assert root.get("viewBox")
    assert_safe(svg)


def test_S10_AC1_the_target_has_ten_concentric_rings_of_different_radii():
    rings = find_all(parse(target_svg()), "circle", "ring")
    assert len(rings) == 10
    assert len({(r.get("cx"), r.get("cy")) for r in rings}) == 1
    radii = [float(r.get("r")) for r in rings]
    assert len(set(radii)) == 10
    assert radii == sorted(radii, reverse=True)  # the biggest ring is drawn first


def test_S10_AC1_the_rings_use_several_colours():
    rings = find_all(parse(target_svg()), "circle", "ring")
    assert len({r.get("fill") for r in rings}) >= 4
    assert all(re.fullmatch(r"#[0-9a-fA-F]{6}", r.get("fill")) for r in rings)


def test_S10_AC1_the_arrow_tip_lands_on_the_bullseye():
    root = parse(target_svg())
    rings = find_all(root, "circle", "ring")
    centre = (float(rings[0].get("cx")), float(rings[0].get("cy")))
    shaft = find_all(root, "line", "shaft")
    assert len(shaft) == 1
    tip = (float(shaft[0].get("x2")), float(shaft[0].get("y2")))
    assert tip == centre


def test_S10_AC1_the_arrow_has_a_head_and_feathers():
    root = parse(target_svg())
    assert len(find_all(root, "polygon", "arrowhead")) == 1
    assert len(find_all(root, "line", "feather")) >= 2


def test_S10_AC1_the_arrow_flies_in_with_a_built_in_animation():
    root = parse(target_svg())
    arrow = [g for g in find_all(root, "g", "arrow")]
    assert len(arrow) == 1
    animations = arrow[0].findall(f"{SVG_NS}animateTransform")
    assert len(animations) == 1
    assert animations[0].get("type") == "translate"
    assert animations[0].get("fill") == "freeze"  # the arrow stays in the target


def test_S10_AC1_the_target_is_the_same_every_time():
    assert target_svg() == target_svg()


def test_S10_AC1_the_title_text_is_readable_by_screen_readers():
    root = parse(target_svg())
    assert find_all(root, "title")[0].text == "A dart hitting a target"


# --- Slice 2: the clock with a pendulum (S13-AC1) --------------------------


@pytest.mark.parametrize(
    "seconds_left,clock_seconds,expected",
    [
        (120, 120, 0),  # full time: the hand points at 12
        (90, 120, 90),  # a quarter gone: 3 o'clock
        (60, 120, 180),  # half gone: 6 o'clock
        (30, 120, 270),  # three quarters gone: 9 o'clock
        (0, 120, 360),  # time up: all the way round
        (45, 90, 180),  # another clock length
        (5, 10, 180),
    ],
)
def test_S13_AC1_the_hand_angle_follows_the_time_that_has_gone(seconds_left, clock_seconds, expected):
    assert clock_hand_angle(seconds_left, clock_seconds) == pytest.approx(expected)


def test_S13_AC1_the_hand_angle_stays_between_zero_and_a_full_turn():
    assert clock_hand_angle(500, 120) == 0  # more time than the limit
    assert clock_hand_angle(-5, 120) == 360  # less than none


def test_S13_AC1_the_hand_never_moves_backwards_as_time_runs_down():
    angles = [clock_hand_angle(left, 120) for left in range(120, -1, -1)]
    assert angles == sorted(angles)


def test_S13_AC1_a_clock_with_no_length_is_refused():
    with pytest.raises(ValueError, match="clock_seconds"):
        clock_hand_angle(5, 0)
    with pytest.raises(ValueError, match="clock_seconds"):
        clock_svg(5, -1)


def hand_direction(svg: str) -> tuple[float, float]:
    """The hand's direction from the clock centre, as (dx, dy) in screen units (y points down)."""
    root = parse(svg)
    face = find_all(root, "circle", "face")[0]
    hand = find_all(root, "line", "hand")[0]
    assert (float(hand.get("x1")), float(hand.get("y1"))) == (
        float(face.get("cx")),
        float(face.get("cy")),
    )
    return float(hand.get("x2")) - float(face.get("cx")), float(hand.get("y2")) - float(face.get("cy"))


@pytest.mark.parametrize(
    "seconds_left,points",
    [
        (120, "up"),
        (90, "right"),
        (60, "down"),
        (30, "left"),
    ],
)
def test_S13_AC1_the_drawn_hand_points_the_way_a_real_clock_hand_would(seconds_left, points):
    dx, dy = hand_direction(clock_svg(seconds_left, 120))
    length = math.hypot(dx, dy)
    assert length > 10
    expected = {"up": (0, -1), "right": (1, 0), "down": (0, 1), "left": (-1, 0)}[points]
    assert dx / length == pytest.approx(expected[0], abs=1e-3)
    assert dy / length == pytest.approx(expected[1], abs=1e-3)


def test_S13_AC1_the_hand_keeps_the_same_length_at_every_time():
    lengths = {round(math.hypot(*hand_direction(clock_svg(s, 120))), 2) for s in range(0, 121, 7)}
    assert len(lengths) == 1


def test_S13_AC1_the_clock_has_a_roof_a_face_twelve_ticks_a_pendulum_and_a_label():
    svg = clock_svg(60, 120)
    root = parse(svg)
    assert_safe(svg)
    assert root.get("viewBox")
    assert len(find_all(root, "polygon", "roof")) == 1
    assert len(find_all(root, "circle", "face")) == 1
    assert len(find_all(root, "line", "tick")) == 12
    assert len(find_all(root, "line", "pendulum-rod")) == 1
    assert len(find_all(root, "circle", "pendulum-bob")) == 1
    labels = [t.text for t in find_all(root, "text")]
    assert labels == ["TIME"]


def test_S13_AC1_the_clock_reports_the_seconds_for_screen_readers():
    root = parse(clock_svg(37, 120))
    assert find_all(root, "title")[0].text == "37 seconds left"
    assert find_all(parse(clock_svg(1, 120)), "title")[0].text == "1 second left"


def test_S13_AC1_the_pendulum_swings_with_a_built_in_animation():
    root = parse(clock_svg(60, 120))
    pendulum = find_all(root, "g", "pendulum")[0]
    animation = pendulum.findall(f"{SVG_NS}animateTransform")
    assert len(animation) == 1
    assert animation[0].get("type") == "rotate"
    assert animation[0].get("repeatCount") == "indefinite"


# --- Slice 3: the hint bulb and the answer blocks --------------------------


def test_S13_AC4_an_unlit_bulb_has_no_glow():
    svg = bulb_svg(lit=False)
    root = parse(svg)
    assert_safe(svg)
    assert root.get("viewBox")
    assert find_all(root, "circle", "glow") == []
    bulb = find_all(root, "circle", "bulb")
    assert len(bulb) == 1
    assert "unlit" in bulb[0].get("class").split()


def test_S13_AC4_a_lit_bulb_glows():
    root = parse(bulb_svg(lit=True))
    assert len(find_all(root, "circle", "glow")) == 1
    bulb = find_all(root, "circle", "bulb")
    assert len(bulb) == 1
    assert "lit" in bulb[0].get("class").split()
    assert "unlit" not in bulb[0].get("class").split()


def test_S13_AC4_a_lit_bulb_is_a_different_colour_from_an_unlit_one():
    lit = find_all(parse(bulb_svg(True)), "circle", "bulb")[0].get("fill")
    unlit = find_all(parse(bulb_svg(False)), "circle", "bulb")[0].get("fill")
    assert lit != unlit


def test_S13_AC4_both_bulbs_carry_the_hints_label_and_a_title():
    for lit, title in ((True, "Hint bulb: on"), (False, "Hint bulb: off")):
        root = parse(bulb_svg(lit))
        assert [t.text for t in find_all(root, "text")] == ["HINTS"]
        assert find_all(root, "title")[0].text == title


def shown(char: str) -> Block:
    return Block(char=char, revealed=True)


def hidden(char: str) -> Block:
    return Block(char=char, revealed=False)


def test_S13_AC1_hidden_letters_are_empty_blocks_and_never_leak_into_the_svg():
    svg = blocks_svg([hidden(c) for c in "QXJ"])
    root = parse(svg)
    assert_safe(svg)
    assert len(find_all(root, "rect", "hidden")) == 3
    assert find_all(root, "rect", "revealed") == []
    assert find_all(root, "text") == []
    # Q, X and J (capitals) appear nowhere else in the markup, so any of them here is a leak.
    for letter in "QXJ":
        assert letter not in svg, letter

def test_S13_AC1_a_revealed_letter_shows_its_character_in_its_block():
    root = parse(blocks_svg([shown("Z"), hidden("e")]))
    assert len(find_all(root, "rect", "revealed")) == 1
    assert len(find_all(root, "rect", "hidden")) == 1
    assert [t.text for t in find_all(root, "text")] == ["Z"]


def test_S13_AC1_blocks_run_left_to_right_in_the_order_of_the_answer():
    root = parse(blocks_svg([hidden("a"), hidden("b"), shown("c")]))
    xs = [float(r.get("x")) for r in find_all(root, "rect")]
    assert xs == sorted(xs) and len(set(xs)) == 3


def test_S13_AC1_a_space_leaves_a_gap_and_draws_nothing():
    plain = parse(blocks_svg([hidden("a"), hidden("b")]))
    spaced = parse(blocks_svg([hidden("a"), shown(" "), hidden("b")]))
    assert len(find_all(spaced, "rect")) == 2
    assert find_all(spaced, "text") == []
    gap_plain = float(find_all(plain, "rect")[1].get("x")) - float(find_all(plain, "rect")[0].get("x"))
    gap_spaced = float(find_all(spaced, "rect")[1].get("x")) - float(find_all(spaced, "rect")[0].get("x"))
    assert gap_spaced > gap_plain


def test_S13_AC1_punctuation_is_shown_as_text_without_a_block():
    root = parse(blocks_svg([hidden("a"), shown("-"), hidden("b")]))
    assert len(find_all(root, "rect")) == 2
    marks = find_all(root, "text", "mark")
    assert [m.text for m in marks] == ["-"]


@pytest.mark.parametrize("char", ["<", ">", "&", '"', "'", "<script>"[0]])
def test_S13_AC1_special_characters_are_escaped_and_come_back_unchanged(char):
    svg = blocks_svg([shown(char)])
    root = parse(svg)  # raises if the SVG is broken
    assert [t.text for t in find_all(root, "text")] == [char]
    assert_safe(svg)


def test_S13_AC1_a_longer_answer_gets_a_wider_picture():
    def width(n: int) -> float:
        return float(parse(blocks_svg([hidden("a")] * n)).get("viewBox").split()[2])

    assert width(3) < width(8) < width(15)


def test_S13_AC1_an_empty_answer_still_gives_well_formed_svg():
    parse(blocks_svg([]))


def test_S13_AC1_the_title_counts_the_letters_found_without_naming_them():
    blocks = [shown("C"), hidden("a"), hidden("b"), shown(" "), shown("-")]
    title = find_all(parse(blocks_svg(blocks)), "title")[0].text
    assert title == "1 of 3 letters found"


# --- Alt text for the pictures (screen readers) ----------------------------

from hitwit.art import TARGET_ALT, blocks_alt, bulb_alt, clock_alt  # noqa: E402


def test_ADR0008_the_picture_descriptions_match_the_titles_inside_the_svg():
    assert find_all(parse(target_svg()), "title")[0].text == TARGET_ALT
    assert find_all(parse(clock_svg(37, 120)), "title")[0].text == clock_alt(37)
    assert find_all(parse(bulb_svg(True)), "title")[0].text == bulb_alt(True)
    blocks = [shown("C"), hidden("a"), hidden("b")]
    assert find_all(parse(blocks_svg(blocks)), "title")[0].text == blocks_alt(blocks)


def test_ADR0008_the_blocks_description_counts_letters_without_naming_them():
    blocks = [shown("Q"), hidden("X"), hidden("J"), shown(" "), shown("-")]
    text = blocks_alt(blocks)
    assert text == "1 of 3 letters found"
    assert not set("XJ") & set(text)  # a hidden letter must never appear


def test_ADR0008_the_clock_description_uses_the_singular_for_one_second():
    assert clock_alt(1) == "1 second left"
    assert clock_alt(0) == "0 seconds left"
    assert clock_alt(120) == "120 seconds left"


def test_ADR0008_the_bulb_description_says_on_or_off():
    assert bulb_alt(True) == "Hint bulb: on"
    assert bulb_alt(False) == "Hint bulb: off"


# --- The natural width of the answer picture (so short answers are not blown up) ---

from hitwit.art import blocks_width  # noqa: E402


def test_ADR0008_blocks_width_matches_the_width_in_the_view_box():
    for blocks in (
        [],
        [hidden("a")],
        [hidden("a"), shown(" "), hidden("b"), shown("-"), shown("3")],
        [hidden(c) for c in "abcdefghijklmnop"],
    ):
        view_box_width = float(parse(blocks_svg(blocks)).get("viewBox").split()[2])
        assert blocks_width(blocks) == view_box_width


def test_ADR0008_a_longer_answer_has_a_bigger_natural_width():
    assert blocks_width([hidden("a")] * 3) < blocks_width([hidden("a")] * 10)


# --- Wrapping long answers (S13-AC6, S13-AC7) ------------------------------

from hypothesis import given  # noqa: E402
from hypothesis import strategies as st  # noqa: E402

from hitwit.art import MAX_LINE_WIDTH, wrap_blocks  # noqa: E402


def blocks_of(text: str, reveal: bool = False) -> list[Block]:
    """Letters hidden unless reveal; every other character shown, as in a real game."""
    return [Block(c, reveal or not (c.isascii() and c.isalpha())) for c in text]


def lines_of(text: str) -> list[str]:
    return ["".join(b.char for b in line) for line in wrap_blocks(blocks_of(text))]


def width_of(line: list[Block]) -> int:
    """A line's width worked out here from the sizes: 36 per letter, 24 per mark, 18 per space."""
    sizes = [36 if b.char.isalpha() else 18 if b.char.isspace() else 24 for b in line]
    return sum(sizes) - 6 if sizes else 0


def test_S13_AC6_a_short_answer_stays_on_one_line():
    assert lines_of("Cricket") == ["Cricket"]
    assert lines_of("3 Idiots") == ["3 Idiots"]
    assert lines_of("Star Wars") == ["Star Wars"]


def test_S13_AC6_an_empty_answer_has_no_lines():
    assert wrap_blocks([]) == []


def test_S13_AC6_a_long_answer_wraps_at_spaces():
    assert lines_of("Dilwale Dulhania Le Jayenge") == ["Dilwale", "Dulhania", "Le Jayenge"]
    assert lines_of("Zindagi Na Milegi Dobara") == ["Zindagi Na", "Milegi", "Dobara"]


def test_S13_AC6_a_hyphen_may_end_a_line():
    assert lines_of("Mughal-E-Azam") == ["Mughal-E-", "Azam"]


def test_S13_AC6_a_word_longer_than_a_line_is_split():
    assert lines_of("Photosynthesis") == ["Photosynt", "hesis"]


def test_S13_AC6_extra_and_edge_spaces_are_dropped():
    assert lines_of("  A  B  ") == ["A B"]


def test_S13_AC6_the_line_limit_holds_a_whole_nine_letter_word():
    assert width_of(blocks_of("Tendulkar")) <= MAX_LINE_WIDTH  # 9 letters, the longest single word kept whole
    assert lines_of("Tendulkar") == ["Tendulkar"]


@given(
    text=st.text(alphabet=st.sampled_from("abcdefghij -3'"), min_size=0, max_size=80),
)
def test_S13_AC6_AC7_wrapping_keeps_every_character_in_order_and_respects_the_limit(text):
    lines = wrap_blocks(blocks_of(text))
    kept = "".join(b.char for line in lines for b in line if not b.char.isspace())
    assert kept == "".join(c for c in text if not c.isspace())
    for line in lines:
        assert line, "an empty line was produced"
        assert not line[0].char.isspace() and not line[-1].char.isspace()
        assert width_of(line) <= MAX_LINE_WIDTH


def test_S13_AC6_the_picture_is_as_wide_as_its_widest_line_plus_padding():
    blocks = blocks_of("Dilwale Dulhania Le Jayenge")
    widest = max(width_of(line) for line in wrap_blocks(blocks))
    assert widest == 336  # "Le Jayenge": 2 letters, a space and 7 letters
    assert blocks_width(blocks) == widest + 8
    assert float(parse(blocks_svg(blocks)).get("viewBox").split()[2]) == widest + 8


def test_S13_AC6_a_one_line_answer_keeps_its_original_height():
    assert float(parse(blocks_svg(blocks_of("Cricket"))).get("viewBox").split()[3]) == 44


def test_S13_AC6_each_extra_line_adds_a_block_height_and_a_gap():
    root = parse(blocks_svg(blocks_of("Dilwale Dulhania Le Jayenge")))
    assert float(root.get("viewBox").split()[3]) == 3 * 36 + 2 * 8 + 8
    ys = sorted({float(r.get("y")) for r in find_all(root, "rect")})
    assert ys == [4, 4 + 44, 4 + 88]


def test_S13_AC6_every_line_is_centred():
    root = parse(blocks_svg(blocks_of("Dilwale Dulhania Le Jayenge")))
    total = float(root.get("viewBox").split()[2])
    by_line: dict[float, list[float]] = {}
    for rect in find_all(root, "rect"):
        by_line.setdefault(float(rect.get("y")), []).append(float(rect.get("x")))
    for xs in by_line.values():
        left, right = min(xs), max(xs) + 30
        assert left == pytest.approx(total - right, abs=0.01)


def test_S13_AC7_wrapped_letters_stay_in_order_top_to_bottom_left_to_right():
    root = parse(blocks_svg(blocks_of("Zindagi Na Milegi Dobara", reveal=True)))
    texts = sorted(find_all(root, "text", "letter"), key=lambda t: (float(t.get("y")), float(t.get("x"))))
    assert "".join(t.text for t in texts) == "ZindagiNaMilegiDobara"


def test_S13_AC7_wrapped_hidden_letters_never_leak():
    svg = blocks_svg(blocks_of("QXJQXJQXJQXJQXJ QXJQXJ QXJ"))
    root = parse(svg)
    assert find_all(root, "text") == []
    for letter in "QXJ":
        assert letter not in svg, letter
    assert len(find_all(root, "rect", "hidden")) == 24  # 15 + 6 + 3 letters


def test_S13_AC7_the_description_still_counts_the_letters_once():
    blocks = blocks_of("Dilwale Dulhania Le Jayenge")
    assert blocks_alt(blocks) == "0 of 24 letters found"


# --- A 3D feel for the target and the arrow (S10-AC1) ----------------------


def element_order(root: ET.Element) -> list[ET.Element]:
    return list(root.iter())


def first_index(root: ET.Element, tag: str, css_class: str) -> int:
    for i, el in enumerate(element_order(root)):
        if el.tag == f"{SVG_NS}{tag}" and css_class in (el.get("class") or "").split():
            return i
    raise AssertionError(f"no {tag}.{css_class}")


def last_index(root: ET.Element, tag: str, css_class: str) -> int:
    found = [
        i
        for i, el in enumerate(element_order(root))
        if el.tag == f"{SVG_NS}{tag}" and css_class in (el.get("class") or "").split()
    ]
    assert found, f"no {tag}.{css_class}"
    return found[-1]


def test_S10_AC1_every_gradient_and_filter_the_picture_uses_is_defined():
    svg = target_svg()
    root = parse(svg)
    defined = {el.get("id") for el in root.iter() if el.get("id")}
    used = set(re.findall(r"url\(#([^)]+)\)", svg))
    assert used, "the 3D look should use gradients"
    assert used <= defined, used - defined


def test_S10_AC1_the_board_has_a_cast_shadow_and_a_thick_edge_behind_the_rings():
    root = parse(target_svg())
    rings = find_all(root, "circle", "ring")
    shadow = find_all(root, "circle", "shadow")
    edge = find_all(root, "circle", "edge")
    assert len(shadow) == 1 and len(edge) == 1
    # The edge peeks out down and to the right, so the board reads as a thick disc.
    assert float(edge[0].get("cx")) > float(rings[0].get("cx"))
    assert float(edge[0].get("cy")) > float(rings[0].get("cy"))
    assert edge[0].get("r") == rings[0].get("r")
    # The shadow falls further away than the edge.
    assert float(shadow[0].get("cy")) > float(edge[0].get("cy"))


def test_S10_AC1_the_layers_are_drawn_back_to_front():
    root = parse(target_svg())
    order = [
        first_index(root, "circle", "shadow"),
        first_index(root, "circle", "edge"),
        first_index(root, "circle", "ring"),
        last_index(root, "circle", "ring"),
        first_index(root, "circle", "sheen"),
        first_index(root, "ellipse", "gloss"),
        first_index(root, "g", "arrow"),
    ]
    assert order == sorted(order) and len(set(order)) == len(order)


def test_S10_AC1_a_soft_sheen_covers_exactly_the_board():
    root = parse(target_svg())
    ring = find_all(root, "circle", "ring")[0]
    sheen = find_all(root, "circle", "sheen")[0]
    assert (sheen.get("cx"), sheen.get("cy"), sheen.get("r")) == (ring.get("cx"), ring.get("cy"), ring.get("r"))
    assert sheen.get("fill").startswith("url(#")


def test_S10_AC1_the_ring_colours_stay_solid_so_the_rings_read_clearly():
    for ring in find_all(parse(target_svg()), "circle", "ring"):
        assert re.fullmatch(r"#[0-9a-fA-F]{6}", ring.get("fill"))


def test_S10_AC1_the_shaft_is_shaded_like_a_round_rod_and_has_a_highlight():
    root = parse(target_svg())
    shaft = find_all(root, "line", "shaft")[0]
    assert shaft.get("stroke").startswith("url(#")
    shine = find_all(root, "line", "shaft-shine")
    assert len(shine) == 1
    # The highlight runs along the upper edge of the rod.
    assert float(shine[0].get("y1")) < float(shaft.get("y1"))


def test_S10_AC1_the_arrow_casts_its_own_shadow_and_carries_it_in_flight():
    root = parse(target_svg())
    arrow = find_all(root, "g", "arrow")[0]
    shadows = [el for el in arrow.iter(f"{SVG_NS}line") if "arrow-shadow" in (el.get("class") or "").split()]
    assert len(shadows) == 1
    shaft = find_all(root, "line", "shaft")[0]
    assert float(shadows[0].get("y1")) > float(shaft.get("y1"))
    assert len(arrow.findall(f"{SVG_NS}animateTransform")) == 1  # the shadow moves with the arrow


def test_S10_AC1_the_arrowhead_has_a_light_face_and_a_shaded_face():
    root = parse(target_svg())
    head = find_all(root, "polygon", "arrowhead")[0]
    shade = find_all(root, "polygon", "arrowhead-shade")
    assert len(shade) == 1
    assert head.get("fill").startswith("url(#")


def test_S10_AC1_the_tail_has_two_fletching_vanes_above_and_below_the_shaft():
    root = parse(target_svg())
    shaft = find_all(root, "line", "shaft")[0]
    middle_y = float(shaft.get("y1"))
    middle_x = (float(shaft.get("x1")) + float(shaft.get("x2"))) / 2
    vanes = find_all(root, "polygon", "vane")
    assert len(vanes) == 2
    for vane in vanes:
        points = [tuple(map(float, p.split(","))) for p in vane.get("points").split()]
        assert all(x > middle_x for x, _ in points)  # near the tail
    ys = [sum(float(p.split(",")[1]) for p in v.get("points").split()) / 4 for v in vanes]
    assert min(ys) < middle_y < max(ys)  # one above, one below


def test_S10_AC1_the_3d_picture_is_still_safe_and_the_same_every_time():
    svg = target_svg()
    assert_safe(svg)
    assert svg == target_svg()
