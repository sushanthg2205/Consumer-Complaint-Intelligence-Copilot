import pytest

from src.rag.prompt_builder import build_rag_prompt


def sample_results():
    return [
        {
            "complaint_id": "CMP000497",
            "product": "Credit card",
            "issue": "Incorrect charges",
            "company": "Atlas Credit Corporation",
            "state": "OH",
            "similarity_score": 0.7034,
            "complaint_text": "Customer disputes a charge.",
        }
    ]


def test_prompt_contains_question():
    result = build_rag_prompt(
        "Why are customers disputing charges?",
        sample_results(),
    )

    assert "Why are customers disputing charges?" in result["user_prompt"]


def test_prompt_contains_source_details():
    result = build_rag_prompt(
        "Explain the complaint.",
        sample_results(),
    )

    assert "CMP000497" in result["user_prompt"]
    assert "Atlas Credit Corporation" in result["user_prompt"]


def test_prompt_contains_grounding_instructions():
    result = build_rag_prompt(
        "Summarize complaints.",
        sample_results(),
    )

    assert "only" in result["system_prompt"].lower()
    assert "complaint IDs" in result["system_prompt"]


def test_prompt_returns_source_metadata():
    result = build_rag_prompt(
        "Explain the complaint.",
        sample_results(),
    )

    assert result["source_count"] == 1
    assert result["source_ids"] == ["CMP000497"]


def test_prompt_rejects_empty_question():
    with pytest.raises(ValueError):
        build_rag_prompt("", sample_results())


def test_prompt_rejects_empty_results():
    with pytest.raises(ValueError):
        build_rag_prompt("Explain complaints", [])
