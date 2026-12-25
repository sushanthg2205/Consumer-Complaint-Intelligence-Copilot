from unittest.mock import Mock

import pytest

from src.agents.query_router import QueryRouter
from src.agents.tool_executor import ComplaintToolExecutor
from src.rag.answer_builder import build_hybrid_answer

HYBRID_QUESTION = (
    "How many personal loan complaints are about "
    "incorrect balances, and give examples?"
)


def test_hybrid_routing():
    router = QueryRouter()

    route = router.route(HYBRID_QUESTION)

    assert route["intent"] == "hybrid"
    assert route["tool"] == "hybrid_search"
    assert route["group_by"] is None


def test_count_only_still_works():
    router = QueryRouter()

    route = router.route(
        "How many personal loan complaints are there?"
    )

    assert route["intent"] == "count"
    assert route["tool"] == "complaint_count"


def test_narrative_only_still_works():
    router = QueryRouter()

    route = router.route(
        "Find complaints about vehicle loan repossession"
    )

    assert route["tool"] == "rag_search"


def test_ranking_still_works():
    router = QueryRouter()

    route = router.route(
        "Which company has the most complaints?"
    )

    assert route["tool"] == "ranking"
    assert route["group_by"] == "company"


def test_trend_still_works():
    router = QueryRouter()

    route = router.route("Show monthly complaint trends")

    assert route["tool"] == "monthly_trend"


def test_hybrid_executes_both_tools():
    analytics = Mock()
    retriever = Mock()

    analytics.complaint_count.return_value = {
        "tool": "complaint_count",
        "total_complaints": 39,
        "data_source": "silver_parquet",
    }

    retriever.search.return_value = [
        {"complaint_text": "My loan balance is incorrect."},
        {"complaint_text": "The balance on my loan is wrong."},
    ]

    executor = ComplaintToolExecutor(
        analytics=analytics,
        retriever=retriever,
    )

    response = executor.execute(
        HYBRID_QUESTION,
        top_k=5,
    )

    assert response["route"]["intent"] == "hybrid"
    assert response["filters"] == {
        "product": "Personal loan",
        "issue": "Incorrect balance",
    }

    assert response["result"]["tool"] == "hybrid_search"

    assert (
        response["result"]["analytics"]["total_complaints"]
        == 39
    )

    assert len(
        response["result"]["retrieval"]["results"]
    ) == 2

    analytics.complaint_count.assert_called_once_with(
        product="Personal loan",
        issue="Incorrect balance",
    )

    retriever.search.assert_called_once_with(
        HYBRID_QUESTION,
        top_k=5,
        candidate_k=50,
        deduplicate=True,
        strict_filters=True,
        product="Personal loan",
        issue="Incorrect balance",
    )


def test_hybrid_explicit_filter_override():
    analytics = Mock()
    retriever = Mock()

    analytics.complaint_count.return_value = {
        "tool": "complaint_count",
        "total_complaints": 10,
    }

    retriever.search.return_value = []

    executor = ComplaintToolExecutor(
        analytics=analytics,
        retriever=retriever,
    )

    response = executor.execute(
        HYBRID_QUESTION,
        filters={
            "product": "Credit card",
            "issue": None,
        },
    )

    assert response["filters"] == {
        "product": "Credit card",
    }

    analytics.complaint_count.assert_called_once_with(
        product="Credit card",
    )


def test_hybrid_answer_uses_exact_count():
    execution = {
        "filters": {
            "product": "Personal loan",
            "issue": "Incorrect balance",
        },
        "result": {
            "tool": "hybrid_search",
            "analytics": {
                "total_complaints": 39,
            },
            "retrieval": {
                "results": [
                    {
                        "complaint_text":
                            "My loan balance is incorrect."
                    },
                ],
            },
        },
    }

    answer = build_hybrid_answer(
        HYBRID_QUESTION,
        execution,
    )

    assert "Total matching complaint records: 39" in answer
    assert "Retrieved records: 1" in answer
    assert "My loan balance is incorrect." in answer
    assert "synthetic" in answer


def test_hybrid_answer_without_narratives():
    execution = {
        "filters": {},
        "result": {
            "tool": "hybrid_search",
            "analytics": {
                "total_complaints": 0,
            },
            "retrieval": {
                "results": [],
            },
        },
    }

    answer = build_hybrid_answer(
        HYBRID_QUESTION,
        execution,
    )

    assert "Total matching complaint records: 0" in answer
    assert "No relevant complaint records were found." in answer


def test_hybrid_answer_rejects_wrong_tool():
    execution = {
        "result": {
            "tool": "complaint_count",
        },
    }

    with pytest.raises(ValueError):
        build_hybrid_answer(
            HYBRID_QUESTION,
            execution,
        )
