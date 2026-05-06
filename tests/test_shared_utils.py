from arabic_agentic_mcp.tools import chunk_text, is_arabic, validate_input


def test_is_arabic_arabic_text():
    assert is_arabic("مرحبا") is True


def test_is_arabic_english_text():
    assert is_arabic("Hello") is False


def test_is_arabic_empty_text():
    assert is_arabic("") is False


def test_is_arabic_mixed_text():
    assert is_arabic("Hello مرحبا") is True


def test_validate_input_valid_arabic_text():
    result = validate_input("نص عربي")
    assert result["valid"] is True
    assert result["error"] is None


def test_validate_input_empty_text():
    result = validate_input("")
    assert result["valid"] is False


def test_validate_input_whitespace_only_text():
    result = validate_input("  ")
    assert result["valid"] is False


def test_validate_input_non_string_text():
    result = validate_input(123)  # type: ignore[arg-type]
    assert result["valid"] is False
    assert "string" in str(result["error"])


def test_validate_input_too_long_text_mentions_max_chars():
    result = validate_input("x" * 10001)
    assert result["valid"] is False
    assert "max_chars" in str(result["error"])


def test_chunk_text_short_text_returns_one_chunk():
    assert chunk_text("هذا نص قصير") == ["هذا نص قصير"]


def test_chunk_text_splits_on_periods():
    text = ("هذه جملة. " * 401).strip()
    chunks = chunk_text(text)
    assert chunks
    assert all(chunk == "هذه جملة" for chunk in chunks)


def test_chunk_text_empty_string_returns_empty_list():
    assert chunk_text("") == []


def test_chunk_text_splits_on_arabic_question_and_exclamation():
    text = ("هل هذا صحيح؟ نعم! " * 201).strip()
    chunks = chunk_text(text)
    assert chunks
    assert "هل هذا صحيح" in chunks
    assert "نعم" in chunks
