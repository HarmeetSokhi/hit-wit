"""S2-AC1, AC2, AC6: word data files. Seam: load_topic(path), load_all_topics(dir)."""
import json
from pathlib import Path

import pytest

from hitwit.words import WordsError, load_all_topics, load_topic

ROOT = Path(__file__).resolve().parents[1]
SHIPPED_TOPICS = {
    "serials",
    "ads_india",
    "ads_australia",
    "ads_international",
    "cricket",
    "players",
    "cricket_international",
    "hollywood",
    "bollywood",
    "miscellaneous",
    "computers",
    "science",
}
FULL_NAMES = {
    "serials": "Serials",
    "ads_india": "Indian ads",
    "ads_australia": "Australian ads",
    "ads_international": "International ads",
    "cricket": "Cricket terms",
    "players": "Cricket players",
    "cricket_international": "International cricket",
    "hollywood": "Hollywood",
    "bollywood": "Bollywood",
    "miscellaneous": "Miscellaneous",
    "computers": "Computers",
    "science": "Science",
}


def write_topic(tmp_path: Path, data, name="cricket.json") -> Path:
    p = tmp_path / name
    p.write_text(data if isinstance(data, str) else json.dumps(data))
    return p


def good(answer="Sachin Tendulkar", hints=("Master Blaster", "Number 10")):
    return {"answer": answer, "hints": list(hints)}


def test_S2_AC1_loads_entries(tmp_path):
    p = write_topic(tmp_path, {"topic": "Cricket", "entries": [good(), good("Wicket")]})
    topic = load_topic(p)
    assert topic.name == "Cricket"
    assert [e.answer for e in topic.entries] == ["Sachin Tendulkar", "Wicket"]
    assert topic.entries[0].hints == ("Master Blaster", "Number 10")


@pytest.mark.parametrize(
    "bad_entry,reason",
    [
        ({"answer": "Wicket", "hints": ["only one"]}, "hints"),
        ({"answer": "Wicket", "hints": ["a", "b", "c"]}, "hints"),
        ({"answer": "Wicket"}, "hints"),
        ({"answer": "Wicket", "hints": ["a", ""]}, "hints"),
        ({"answer": "Wicket", "hints": ["a", 5]}, "hints"),
        ({"hints": ["a", "b"]}, "answer"),
        ({"answer": "", "hints": ["a", "b"]}, "answer"),
        ({"answer": "123 !!", "hints": ["a", "b"]}, "letter"),
        ({"answer": 42, "hints": ["a", "b"]}, "answer"),
    ],
)
def test_S2_AC2_bad_entry_is_rejected_with_file_and_position(tmp_path, bad_entry, reason):
    p = write_topic(tmp_path, {"topic": "Cricket", "entries": [good(), bad_entry]})
    with pytest.raises(WordsError) as err:
        load_topic(p)
    message = str(err.value)
    assert "cricket.json" in message
    assert "entry 2" in message
    assert reason in message


@pytest.mark.parametrize(
    "data",
    [
        "not json at all",
        {"entries": [good()]},
        {"topic": "Cricket"},
        {"topic": "Cricket", "entries": []},
        {"topic": "Cricket", "entries": "nope"},
        ["a", "list"],
    ],
)
def test_S2_AC2_bad_file_shape_is_rejected(tmp_path, data):
    with pytest.raises(WordsError, match="cricket.json"):
        load_topic(write_topic(tmp_path, data))


def test_S2_AC2_missing_file_is_a_clear_error(tmp_path):
    with pytest.raises(WordsError, match="nothing.json"):
        load_topic(tmp_path / "nothing.json")


def test_S2_AC1_load_all_topics_keys_by_file_name(tmp_path):
    write_topic(tmp_path, {"topic": "Cricket", "entries": [good()]}, "cricket.json")
    write_topic(tmp_path, {"topic": "Science", "entries": [good("Atom")]}, "science.json")
    topics = load_all_topics(tmp_path)
    assert set(topics) == {"cricket", "science"}
    assert topics["science"].name == "Science"


def test_S2_AC2_load_all_topics_fails_when_any_file_is_bad(tmp_path):
    write_topic(tmp_path, {"topic": "Cricket", "entries": [good()]}, "cricket.json")
    write_topic(tmp_path, "{broken", "science.json")
    with pytest.raises(WordsError, match="science.json"):
        load_all_topics(tmp_path)


def test_S2_AC6_every_shipped_topic_has_exactly_fifteen_answers():
    topics = load_all_topics(ROOT / "data" / "words")
    assert {k: len(v.entries) for k, v in topics.items()} == {k: 15 for k in SHIPPED_TOPICS}


def test_S11_AC6_every_shipped_topic_has_its_full_name():
    topics = load_all_topics(ROOT / "data" / "words")
    assert {k: v.name for k, v in topics.items()} == FULL_NAMES


def test_S2_AC6_no_answer_appears_in_two_topics():
    topics = load_all_topics(ROOT / "data" / "words")
    seen: dict[str, str] = {}
    for key, topic in topics.items():
        for entry in topic.entries:
            name = entry.answer.lower()
            assert name not in seen, f"{entry.answer!r} is in both {seen[name]} and {key}"
            seen[name] = key


def test_S2_AC6_shipped_hints_do_not_give_the_answer_away():
    topics = load_all_topics(ROOT / "data" / "words")
    for key, topic in topics.items():
        for entry in topic.entries:
            for hint in entry.hints:
                assert entry.answer.lower() not in hint.lower(), (key, entry.answer, hint)


def test_S2_AC6_shipped_answers_are_unique_within_a_topic():
    topics = load_all_topics(ROOT / "data" / "words")
    for key, topic in topics.items():
        answers = [e.answer.lower() for e in topic.entries]
        assert len(answers) == len(set(answers)), key


def test_S2_AC6_shipped_data_has_all_nine_topics_with_answers():
    topics = load_all_topics(ROOT / "data" / "words")
    assert set(topics) == SHIPPED_TOPICS
    for key, topic in topics.items():
        assert len(topic.entries) >= 1, key


# --- Letter range and messages (found by mutation testing) -----------------


@pytest.mark.parametrize("answer", ["A", "Z", "a", "z", "-a-", "9Z9"])
def test_S2_AC2_an_answer_with_only_the_first_or_last_letter_is_accepted(tmp_path, answer):
    p = write_topic(tmp_path, {"topic": "T", "entries": [good(answer)]})
    assert load_topic(p).entries[0].answer == answer


@pytest.mark.parametrize("answer", ["[", "_", "`", "[]_`", "@"])
def test_S2_AC2_characters_next_to_the_alphabet_are_not_letters(tmp_path, answer):
    p = write_topic(tmp_path, {"topic": "T", "entries": [good(answer)]})
    with pytest.raises(WordsError, match="letter"):
        load_topic(p)


def test_S2_AC2_an_entry_that_is_not_an_object_says_what_is_expected(tmp_path):
    p = write_topic(tmp_path, {"topic": "T", "entries": ["just text"]})
    with pytest.raises(WordsError, match=r"entry 1.*object"):
        load_topic(p)


def test_S2_AC2_a_blank_answer_says_what_is_wrong(tmp_path):
    p = write_topic(tmp_path, {"topic": "T", "entries": [{"answer": " ", "hints": ["a", "b"]}]})
    with pytest.raises(WordsError, match=r"entry 1.*'answer' must be a non-empty string"):
        load_topic(p)
