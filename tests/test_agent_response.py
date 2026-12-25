"""Unit tests for the unified complaint agent response layer."""

import pytest

from src.agents.agent_response import build_agent_response


def make_execution(tool, result, filters=None):
    return {
        "question": "Test complaint question",
        "route": {
            "tool": tool,
        },
        "filters": filters or {},
        "result": result,
    }


def test_complaint_count_response():
    analytics = {
        "tool": "complaint_count",
        "total_complaints": 203,
        "filters": {"product": "Personal loan"},
        "data_source": "silver_parquet",
    }

    execution = make_execution(
        "complaint_count",
        analytics,
        {"product": "Personal loan"},
    )

    response = build_agent_response(execution)

    assert response["tool"] == "complaint_count"
    assert response["analytics"]["total_complaints"] == 203
    assert "203" in response["answer"]
    assert response["source_count"] == 0
    assert response["sources"] == []
    assert response["filters"]["product"] == "Personal loan"


def test_zero_complaint_count_response():
    execution = make_execution(
        "complaint_count",
        {
            "tool": "complaint_count",
            "total_complaints": 0,
            "filters": {},
        },
    )

    response = build_agent_response(execution)

    assert response["analytics"]["total_complaints"] == 0
    assert "0" in response["answer"]


def test_ranking_response():
    analytics = {
        "tool": "ranking",
        "group_by": "company",
        "filters": {},
        "results": [
            {
                "company": "Crescent Capital",
                "total_complaints": 127,
            },
            {
                "company": "Atlas Credit Corporation",
                "total_complaints": 112,
            },
        ],
    }

    response = build_agent_response(
        make_execution("ranking", analytics)
    )

    assert response["tool"] == "ranking"
    assert response["analytics"]["group_by"] == "company"
    assert len(response["analytics"]["results"]) == 2
    assert response["source_count"] == 0


def test_monthly_trend_response():
    analytics = {
        "tool": "monthly_trend",
        "filters": {},
        "results": [
            {
                "year_month": "2025-11",
                "total_complaints": 40,
            },
            {
                "year_month": "2025-12",
                "total_complaints": 60,
            },
        ],
    }

    response = build_agent_response(
        make_execution("monthly_trend", analytics)
    )

    assert response["tool"] == "monthly_trend"
    assert len(response["analytics"]["results"]) == 2
    assert response["analytics"]["results"][1][
        "year_month"
    ] == "2025-12"


def test_narrative_response_without_results():
    execution = make_execution(
        "rag_search",
        {
            "tool": "rag_search",
            "results": [],
            "filters": {},
        },
    )

    response = build_agent_response(execution)

    assert response["tool"] == "rag_search"
    assert response["source_count"] == 0
    assert response["source_ids"] == []
    assert response["analytics"] is None
    assert "No relevant complaint records" in response["answer"]


def test_hybrid_response_without_retrieved_records():
    filters = {
        "product": "Personal loan",
        "issue": "Incorrect balance",
    }

    execution = make_execution(
        "hybrid_search",
        {
            "tool": "hybrid_search",
            "analytics": {
                "tool": "complaint_count",
                "total_complaints": 39,
                "filters": filters,
            },
            "retrieval": {
                "tool": "rag_search",
                "results": [],
            },
            "filters": filters,
        },
        filters,
    )

    response = build_agent_response(execution)

    assert response["tool"] == "hybrid_search"
    assert response["analytics"]["total_complaints"] == 39
    assert response["source_count"] == 0
    assert response["filters"] == filters
    assert "39" in response["answer"]


def test_unsupported_tool_raises_error():
    execution = make_execution(
        "unsupported_tool",
        {"tool": "unsupported_tool"},
    )

    with pytest.raises(ValueError, match="Unsupported tool"):
        build_agent_response(execution)
