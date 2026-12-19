import json
from pathlib import Path

import pandas as pd

BRONZE = Path("data/bronze/consumer_complaints.parquet")
SILVER = Path("data/silver/consumer_complaints.parquet")
GOLD = Path("data/gold")

REQUIRED_COLUMNS = [
    "complaint_id",
    "date_received",
    "product",
    "issue",
    "company",
    "complaint_text",
]


def test_bronze_file_exists():
    assert BRONZE.exists()


def test_bronze_has_records_and_unique_ids():
    df = pd.read_parquet(BRONZE)
    assert len(df) == 1000
    assert df["complaint_id"].is_unique


def test_silver_file_exists():
    assert SILVER.exists()


def test_silver_has_required_columns():
    df = pd.read_parquet(SILVER)
    assert all(column in df.columns for column in REQUIRED_COLUMNS)


def test_silver_has_no_missing_required_values():
    df = pd.read_parquet(SILVER)
    assert df[REQUIRED_COLUMNS].notna().all().all()


def test_silver_has_unique_complaint_ids():
    df = pd.read_parquet(SILVER)
    assert df["complaint_id"].is_unique


def test_gold_tables_exist():
    filenames = [
        "gold_product_analytics.parquet",
        "gold_company_analytics.parquet",
        "gold_issue_analytics.parquet",
        "gold_state_analytics.parquet",
        "gold_monthly_analytics.parquet",
    ]
    for filename in filenames:
        assert (GOLD / filename).exists()


def test_gold_product_totals():
    df = pd.read_parquet(GOLD / "gold_product_analytics.parquet")
    assert df["total_complaints"].sum() == 1000


def test_gold_company_totals():
    df = pd.read_parquet(GOLD / "gold_company_analytics.parquet")
    assert df["total_complaints"].sum() == 1000


def test_gold_kpi_summary():
    with (GOLD / "gold_kpi_summary.json").open() as file:
        kpis = json.load(file)

    assert kpis["total_complaints"] == 1000
    assert kpis["unique_companies"] == 10
    assert kpis["unique_products"] == 5
