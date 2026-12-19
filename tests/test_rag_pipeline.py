
from unittest.mock import patch

import pytest

from src.rag.rag_pipeline import ConsumerComplaintRAG


@pytest.fixture
def sample_results():
    return [
        {
            "complaint_id": "CMP000001",
            "date_received": "2025-01-10",
            "product": "Credit card",
            "sub_product": "General-purpose credit card",
            "issue": "Incorrect charges",
            "sub_issue": "Unexpected charge",
            "company": "Atlas Credit Corporation",
            "state": "NY",
            "complaint_text": (
                "Customer reported an unexpected credit card charge."
            ),
            "similarity_score": 0.85
        }
    ]


@patch("src.rag.rag_pipeline.ComplaintRetriever")
def test_successful_rag_question(
    mock_retriever_class,
    sample_results
):
    mock_retriever = mock_retriever_class.return_value
    mock_retriever.search.return_value = sample_results

    rag = ConsumerComplaintRAG()
    result = rag.ask("What credit card problems are reported?")

    assert result["source_count"] == 1
    assert result["source_ids"] == ["CMP000001"]

    assert "unexpected credit card charge" in result["answer"]

    assert "Retrieved evidence summary" in result["evidence_summary"]

    assert result["model"] == "Python Deterministic Answer Builder"


def test_empty_question():
    with patch("src.rag.rag_pipeline.ComplaintRetriever"):
        rag = ConsumerComplaintRAG()

        with pytest.raises(ValueError):
            rag.ask("")


@patch("src.rag.rag_pipeline.ComplaintRetriever")
def test_no_retrieved_results(mock_retriever_class):

    mock_retriever = mock_retriever_class.return_value
    mock_retriever.search.return_value = []

    rag = ConsumerComplaintRAG()
    result = rag.ask("Unknown complaint")

    assert result["source_count"] == 0
    assert result["source_ids"] == []
    assert result["sources"] == []
    assert result["model"] == "Python Deterministic Answer Builder"
    assert result["answer"] == "No relevant complaint records were found."
