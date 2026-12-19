import pytest

from src.rag.retriever import ComplaintRetriever


@pytest.fixture(scope="module")
def retriever():
    return ComplaintRetriever()


def test_search_returns_requested_number_of_results(retriever):
    results = retriever.search(
        "Customers complaining about incorrect credit card charges",
        top_k=5,
    )

    assert len(results) == 5


def test_search_results_contain_required_fields(retriever):
    results = retriever.search(
        "Problems with loan servicing",
        top_k=3,
    )

    required_fields = {
        "similarity_score",
        "complaint_id",
        "product",
        "issue",
        "company",
        "state",
        "complaint_text",
    }

    for result in results:
        assert required_fields.issubset(result.keys())


def test_similarity_scores_are_valid(retriever):
    results = retriever.search(
        "Unrecognized charges on a credit card statement",
        top_k=5,
    )

    for result in results:
        assert -1.0 <= result["similarity_score"] <= 1.0


def test_search_rejects_empty_question(retriever):
    with pytest.raises(ValueError):
        retriever.search("")


def test_search_rejects_invalid_top_k(retriever):
    with pytest.raises(ValueError):
        retriever.search("Credit card billing issue", top_k=0)


def test_search_does_not_return_more_than_available(retriever):
    results = retriever.search(
        "Consumer complaints",
        top_k=2000,
    )

    assert len(results) == 1000
