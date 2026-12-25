"""Tests for complaint tool routing and execution."""

from unittest.mock import Mock

import pytest

from src.agents.tool_executor import ComplaintToolExecutor


@pytest.fixture
def executor():
    analytics = Mock()
    retriever = Mock()

    return ComplaintToolExecutor(
        analytics=analytics,
        retriever=retriever,
    )


def test_count_execution(executor):
    executor.analytics.complaint_count.return_value = {
        "tool": "complaint_count",
        "total_complaints": 203,
        "filters": {"product": "Personal loan"},
        "data_source": "silver_parquet",
    }

    response = executor.execute(
        "How many personal loan complaints are there?",
        filters={"product": "Personal loan"},
    )

    assert response["route"]["tool"] == "complaint_count"
    assert response["result"]["total_complaints"] == 203

    executor.analytics.complaint_count.assert_called_once_with(
        product="Personal loan"
    )


def test_ranking_execution(executor):
    executor.analytics.ranking.return_value = {
        "tool": "ranking",
        "group_by": "company",
        "results": [
            {
                "company": "Crescent Capital",
                "total_complaints": 127,
            }
        ],
    }

    response = executor.execute(
        "Which company has the most complaints?",
        limit=5,
    )

    assert response["route"]["tool"] == "ranking"
    assert response["result"]["group_by"] == "company"

    executor.analytics.ranking.assert_called_once_with(
        group_by="company",
        limit=5,
    )


def test_trend_execution(executor):
    executor.analytics.monthly_trend.return_value = {
        "tool": "monthly_trend",
        "results": [
            {
                "year_month": "2024-01",
                "total_complaints": 36,
            }
        ],
    }

    response = executor.execute(
        "Show monthly complaint trends"
    )

    assert response["route"]["tool"] == "monthly_trend"
    assert len(response["result"]["results"]) == 1

    executor.analytics.monthly_trend.assert_called_once_with()


def test_rag_execution(executor):
    executor.retriever.search.return_value = [
        {"complaint_id": "CMP000001"}
    ]

    response = executor.execute(
        "Find complaints about credit card charges",
        filters={"product": "Credit card"},
    )

    assert response["route"]["tool"] == "rag_search"
    assert len(response["result"]["results"]) == 1

    assert response["filters"] == {
        "product": "Credit card",
        "issue": "Incorrect charges",
    }

    executor.retriever.search.assert_called_once_with(
        "Find complaints about credit card charges",
        top_k=5,
        candidate_k=50,
        deduplicate=True,
        strict_filters=True,
        product="Credit card",
        issue="Incorrect charges",
    )


def test_invalid_filter(executor):
    with pytest.raises(
        ValueError,
        match="Unsupported filters",
    ):
        executor.execute(
            "How many complaints are there?",
            filters={"invalid_filter": "value"},
        )


def test_empty_question(executor):
    with pytest.raises(ValueError):
        executor.execute("")


def test_sql_does_not_call_retriever(executor):
    executor.analytics.complaint_count.return_value = {
        "tool": "complaint_count",
        "total_complaints": 1000,
    }

    response = executor.execute(
        "What is the total number of complaints?"
    )

    assert response["route"]["tool"] == "complaint_count"
    assert response["result"]["total_complaints"] == 1000

    executor.analytics.complaint_count.assert_called_once_with()
    executor.retriever.search.assert_not_called()
