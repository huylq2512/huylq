import pytest

from app.ai.rag.chunking import chunk_text, normalize_text
from app.ai.rag.retrieval import lexical_overlap


def test_normalisation_cleans_whitespace_and_control_characters():
    raw = "Hello\x00   world  !\r\n\r\n\r\n\r\nNext\tparagraph  "

    assert normalize_text(raw) == "Hello world !\n\nNext paragraph"


def test_normalisation_applies_unicode_nfkc():
    assert normalize_text("ｆｕｌｌｗｉｄｔｈ ①") == "fullwidth 1"


def test_empty_and_whitespace_only_text_gives_no_chunks():
    assert chunk_text("") == [] and chunk_text(" \n\t ") == []


def test_short_text_is_a_single_chunk():
    chunks = chunk_text("Refunds are processed within 14 days.")

    assert [c.text for c in chunks] == ["Refunds are processed within 14 days."]
    assert chunks[0].index == 0 and chunks[0].token_estimate >= 1


def test_chunks_respect_the_size_limit_and_keep_all_content():
    sentences = [f"Sentence number {i} talks about topic {i} in some detail." for i in range(200)]
    text = " ".join(sentences)

    chunks = chunk_text(text, max_chars=400, overlap=80)

    assert len(chunks) > 5
    assert all(len(c.text) <= 400 for c in chunks)
    assert [c.index for c in chunks] == list(range(len(chunks)))
    joined = " ".join(c.text for c in chunks)
    assert all(f"Sentence number {i} " in joined for i in range(200))  # nothing lost


def test_consecutive_chunks_overlap():
    text = "\n\n".join(f"Paragraph {i} " + "word " * 40 for i in range(12))

    chunks = chunk_text(text, max_chars=500, overlap=100)

    assert len(chunks) >= 2
    for before, after in zip(chunks, chunks[1:]):
        tail_words = before.text.split()[-3:]
        assert any(word in after.text for word in tail_words)


def test_text_without_punctuation_is_hard_cut():
    chunks = chunk_text("x" * 5000, max_chars=1000, overlap=100)

    assert all(len(c.text) <= 1000 for c in chunks) and sum(len(c.text) for c in chunks) >= 5000


@pytest.mark.parametrize(("max_chars", "overlap"), [(0, 0), (100, 100), (100, -1), (-5, 0)])
def test_invalid_parameters_are_rejected(max_chars, overlap):
    with pytest.raises(ValueError):
        chunk_text("text", max_chars=max_chars, overlap=overlap)


def test_vietnamese_text_is_preserved():
    chunks = chunk_text("Chính sách hoàn tiền: khách hàng được hoàn tiền trong vòng 14 ngày.")

    assert "hoàn tiền" in chunks[0].text


def test_lexical_overlap():
    assert lexical_overlap("refund policy days", "The refund policy allows 14 days") == 1.0
    assert lexical_overlap("refund policy", "shipping costs") == 0.0
    assert lexical_overlap("a an", "anything") == 0.0  # no words of 3+ letters
