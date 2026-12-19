
import pytest

from src.rag.answer_builder import build_grounded_answer


@pytest.fixture
def sample_results():
    return [
        {
            "complaint_id": "CMP001",
            "complaint_text": "I was charged twice for the same transaction.",
            "sub_issue": "Unexpected charge"
        },
        {
            "complaint_id": "CMP002",
            "complaint_text": "I was charged twice for the same transaction.",
            "sub_issue": "Unclear explanation"
        },
        {
            "complaint_id": "CMP003",
            "complaint_text": "My statement contains an incorrect charge.",
            "sub_issue": "Incorrect information"
        }
    ]


def test_answer_contains_original_narratives(sample_results):
    answer = build_grounded_answer(
        "What problems are customers reporting?",
        sample_results
    )

    assert "charged twice for the same transaction" in answer
    assert "incorrect charge" in answer


def test_answer_counts_repeated_narratives(sample_results):
    answer = build_grounded_answer(
        "What problems are customers reporting?",
        sample_results
    )

    assert '2 record(s)' in answer
    assert '1 record(s)' in answer


def test_answer_does_not_present_metadata_as_customer_facts(sample_results):
    answer = build_grounded_answer(
        "What problems are customers reporting?",
        sample_results
    )

    assert "Unexpected charge" not in answer
    assert "Unclear explanation" not in answer


def test_answer_handles_empty_results():
    answer = build_grounded_answer("Find complaints", [])

    assert answer == "No relevant complaint records were found."


def test_answer_handles_missing_narratives():
    results = [
        {"complaint_id": "CMP004", "complaint_text": ""}
    ]

    answer = build_grounded_answer("Find complaints", results)

    assert "do not contain usable complaint narratives" in answer


def test_answer_rejects_empty_question(sample_results):
    with pytest.raises(ValueError):
        build_grounded_answer("", sample_results)
