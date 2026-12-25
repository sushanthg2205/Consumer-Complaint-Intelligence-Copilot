import pandas as pd
import pytest

from src.analytics.analytics_tools import ComplaintAnalytics


@pytest.fixture
def analytics(tmp_path):
    data = pd.DataFrame(
        [
            {
                "product": "Personal loan",
                "issue": "Incorrect balance",
                "company": "Company A",
                "state": "CA",
                "date_received": "2025-01-10",
            },
            {
                "product": "Personal loan",
                "issue": "Incorrect balance",
                "company": "Company B",
                "state": "NY",
                "date_received": "2025-01-15",
            },
            {
                "product": "Credit card",
                "issue": "Incorrect charges",
                "company": "Company A",
                "state": "CA",
                "date_received": "2025-02-05",
            },
        ]
    )

    path = tmp_path / "complaints.parquet"
    data.to_parquet(path, index=False)

    return ComplaintAnalytics(silver_file=path)


def test_total_complaint_count(analytics):
    result = analytics.complaint_count()

    assert result["total_complaints"] == 3


def test_filtered_complaint_count(analytics):
    result = analytics.complaint_count(
        product="Personal loan",
        issue="Incorrect balance",
    )

    assert result["total_complaints"] == 2


def test_company_ranking(analytics):
    result = analytics.ranking("company", limit=2)

    assert result["results"][0]["company"] == "Company A"
    assert result["results"][0]["total_complaints"] == 2


def test_monthly_trend(analytics):
    result = analytics.monthly_trend()

    assert result["results"] == [
        {
            "year_month": "2025-01",
            "total_complaints": 2,
        },
        {
            "year_month": "2025-02",
            "total_complaints": 1,
        },
    ]


def test_no_matching_records(analytics):
    result = analytics.complaint_count(
        company="Unknown Company"
    )

    assert result["total_complaints"] == 0


def test_invalid_grouping(analytics):
    with pytest.raises(ValueError):
        analytics.ranking("unsupported_column")


def test_invalid_limit(analytics):
    with pytest.raises(ValueError):
        analytics.ranking("company", limit=0)


def test_case_insensitive_filter(analytics):
    result = analytics.complaint_count(
        product="personal loan"
    )

    assert result["total_complaints"] == 2


def test_multiple_filters(analytics):
    result = analytics.complaint_count(
        product="Personal loan",
        state="CA",
    )

    assert result["total_complaints"] == 1
