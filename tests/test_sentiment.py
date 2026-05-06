import pytest

pytestmark = pytest.mark.heavy


def test_sentiment_positive():
    from arabic_agentic_mcp.tools.sentiment import analyze_sentiment

    result = analyze_sentiment("المنتج رائع جداً وأنصح به بشدة")
    assert result["success"] is True
    assert result["sentiment"] in ["positive", "negative", "neutral"]
    assert 0.0 <= result["score"] <= 1.0


def test_sentiment_negative():
    from arabic_agentic_mcp.tools.sentiment import analyze_sentiment

    result = analyze_sentiment("هذا المنتج سيء جداً ولا أنصح به أبداً")
    assert result["success"] is True


def test_sentiment_empty():
    from arabic_agentic_mcp.tools.sentiment import analyze_sentiment

    result = analyze_sentiment("")
    assert result["success"] is False


def test_sentiment_long_text():
    from arabic_agentic_mcp.tools.sentiment import analyze_sentiment

    long_text = "المنتج جيد ومفيد جداً. " * 300
    result = analyze_sentiment(long_text)
    assert result["success"] is True
    assert result["chunks_analyzed"] > 1
