import json
from pathlib import Path

import pandas as pd

SILVER_FILE = Path("data/silver/consumer_complaints.parquet")
GOLD_DIR = Path("data/gold")


def save_table(df, filename):
    output = GOLD_DIR / filename
    df.to_parquet(output, engine="pyarrow", index=False)
    print("Created:", output, "| Rows:", len(df))


def main():
    if not SILVER_FILE.exists():
        raise FileNotFoundError("Silver dataset not found.")

    GOLD_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(SILVER_FILE)

    if df.empty:
        raise ValueError("Silver dataset is empty.")

    df["date_received"] = pd.to_datetime(df["date_received"])
    df["year_month"] = df["date_received"].dt.to_period("M").astype(str)

    # 1. Product analytics
    product = (
        df.groupby("product")
        .agg(
            total_complaints=("complaint_id", "count"),
            companies=("company", "nunique"),
            states=("state", "nunique"),
        )
        .reset_index()
        .sort_values("total_complaints", ascending=False)
    )
    save_table(product, "gold_product_analytics.parquet")

    # 2. Company analytics
    company = (
        df.groupby("company")
        .agg(
            total_complaints=("complaint_id", "count"),
            products=("product", "nunique"),
            states=("state", "nunique"),
            timely_responses=("timely_response", lambda x: (x == "Yes").sum()),
        )
        .reset_index()
        .sort_values("total_complaints", ascending=False)
    )
    company["timely_response_rate_pct"] = (
        company["timely_responses"] / company["total_complaints"] * 100
    ).round(2)
    save_table(company, "gold_company_analytics.parquet")

    # 3. Issue analytics
    issue = (
        df.groupby(["product", "issue"])
        .agg(total_complaints=("complaint_id", "count"))
        .reset_index()
        .sort_values("total_complaints", ascending=False)
    )
    save_table(issue, "gold_issue_analytics.parquet")

    # 4. State analytics
    state = (
        df.groupby("state")
        .agg(
            total_complaints=("complaint_id", "count"),
            products=("product", "nunique"),
            companies=("company", "nunique"),
        )
        .reset_index()
        .sort_values("total_complaints", ascending=False)
    )
    save_table(state, "gold_state_analytics.parquet")

    # 5. Monthly analytics
    monthly = (
        df.groupby("year_month")
        .agg(total_complaints=("complaint_id", "count"))
        .reset_index()
        .sort_values("year_month")
    )
    save_table(monthly, "gold_monthly_analytics.parquet")

    # 6. Overall KPI summary
    total = len(df)
    timely = int((df["timely_response"] == "Yes").sum())
    disputed = int((df["consumer_disputed"] == "Yes").sum())

    kpis = {
        "total_complaints": total,
        "unique_companies": int(df["company"].nunique()),
        "unique_products": int(df["product"].nunique()),
        "unique_states": int(df["state"].nunique()),
        "timely_responses": timely,
        "untimely_responses": total - timely,
        "timely_response_rate_pct": round(timely / total * 100, 2),
        "consumer_disputed_complaints": disputed,
        "consumer_disputed_rate_pct": round(disputed / total * 100, 2),
        "top_product": str(product.iloc[0]["product"]),
        "top_company": str(company.iloc[0]["company"]),
        "top_issue": str(
            df["issue"].value_counts().index[0]
        ),
        "data_source": "Synthetic development dataset",
    }

    with (GOLD_DIR / "gold_kpi_summary.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(kpis, file, indent=4)

    print("Created:", GOLD_DIR / "gold_kpi_summary.json")
    print("\nGOLD LAYER COMPLETED")
    print("=" * 55)
    print(json.dumps(kpis, indent=4))


if __name__ == "__main__":
    main()
