import pytest

pytestmark = pytest.mark.heavy


def test_dialect_levantine():
    from arabic_agentic_mcp.tools.dialect import detect_dialect

    result = detect_dialect("شو هاد الحكي يا زلمة مش معقول والله")
    assert result["success"] is True
    assert result["dialect"] in ["levantine", "other", "msa"]


def test_dialect_egyptian():
    from arabic_agentic_mcp.tools.dialect import detect_dialect

    result = detect_dialect("إيه ده يا عم الحاج كلام فاضي")
    assert result["success"] is True
    assert "confidence" in result


def test_dialect_empty():
    from arabic_agentic_mcp.tools.dialect import detect_dialect

    result = detect_dialect("")
    assert result["success"] is False


def test_dialect_top3():
    from arabic_agentic_mcp.tools.dialect import detect_dialect

    result = detect_dialect("إن الله لا يغير ما بقوم")
    assert result["success"] is True
    assert len(result["top_3"]) <= 3
