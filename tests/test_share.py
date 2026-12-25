"""U7 share line (S14-AC11). Seam: share_text(topic_label, level, score)."""
from hitwit.game import Level
from hitwit.share import share_text


def test_S14_AC11_the_share_line_names_the_score_topic_and_level():
    assert (
        share_text("Cricket", Level.EXPERT, 3700)
        == "I scored 3700 on HIT WIT: Cricket, Expert. Can you beat it?"
    )


def test_S14_AC11_the_level_is_written_in_sentence_case():
    assert "Novice" in share_text("Science", Level.NOVICE, 1900)


def test_S14_AC11_the_line_carries_no_answer_and_no_hint():
    text = share_text("Bollywood", Level.NOVICE, 2000)
    assert text == "I scored 2000 on HIT WIT: Bollywood, Novice. Can you beat it?"
