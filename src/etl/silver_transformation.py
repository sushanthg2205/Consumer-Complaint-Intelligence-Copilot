import json
from pathlib import Path

import pandas as pd

BRONZE_FILE = Path("data/bronze/consumer_complaints.parquet")
SILVER_DIR = Path("data/silver")
SILVER_FILE = SILVER_DIR / "consumer_complaints.parquet"
REPORT_FILE = SILVER_DIR / "data_quality_report.json"

REQUIRED_COLUMNS = [
    "complaint_id",
    "date_received",
    "product",
    "issue",
    "company",
    "complaint_text",
]


def main():
    if not BRONZE_FILE.exists():
        raise FileNotFoundError("Bronze Parquet file not found.")

    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(BRONZE_FILE)
    original_count = len(df)

    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]
    if missing_columns:
        raise ValueError(
            "Missing required columns: {}".format(missing_columns)
        )

    # Remove leading and trailing whitespace from text fields.
    text_columns = df.select_dtypes(include=["object"]).columns
    for column in text_columns:
        df[column] = df[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    # Normalize response-status values.
    for column in ["timely_response", "consumer_disputed"]:
        if column in df.columns:
            df[column] = df[column].str.title()

    # Convert complaint dates to datetime.
    df["date_received"] = pd.to_datetime(
        df["date_received"], errors="coerce"
    )

    # Count records with missing required values.
    missing_required = df[REQUIRED_COLUMNS].isna().any(axis=1)
    missing_required_count = int(missing_required.sum())

    # Remove records with missing required values.
    df = df.loc[~missing_required].copy()

    # Remove duplicate complaint IDs, keeping the first occurrence.
    duplicate_count = int(df["complaint_id"].duplicated().sum())
    df = df.drop_duplicates(
        subset=["complaint_id"], keep="first"
    ).copy()

    # Sort records by complaint date.
    df = df.sort_values(
        by=["date_received", "complaint_id"]
    ).reset_index(drop=True)

    # Save the Silver dataset.
    df.to_parquet(SILVER_FILE, engine="pyarrow", index=False)

    # Build a quality report.
    report = {
        "source": str(BRONZE_FILE),
        "output": str(SILVER_FILE),
        "original_records": original_count,
        "records_with_missing_required_values": missing_required_count,
        "duplicate_complaint_ids_removed": duplicate_count,
        "silver_records": len(df),
        "records_removed_total": original_count - len(df),
        "records_with_null_values_after_cleaning": int(
            df[REQUIRED_COLUMNS].isna().sum().sum()
        ),
        "unique_complaint_ids": int(df["complaint_id"].nunique()),
        "quality_status": "PASSED" if not df.empty else "FAILED",
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("=" * 55)
    print("SILVER TRANSFORMATION COMPLETED")
    print("=" * 55)
    print("Original records:", original_count)
    print("Missing required records removed:", missing_required_count)
    print("Duplicate IDs removed:", duplicate_count)
    print("Silver records:", len(df))
    print("Silver columns:", len(df.columns))
    print("Quality status:", report["quality_status"])
    print("Silver output:", SILVER_FILE)
    print("Quality report:", REPORT_FILE)


if __name__ == "__main__":
    main()
