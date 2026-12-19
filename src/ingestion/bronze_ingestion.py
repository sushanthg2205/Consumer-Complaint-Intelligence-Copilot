from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/consumer_complaints.csv")
BRONZE_DIR = Path("data/bronze")
BRONZE_FILE = BRONZE_DIR / "consumer_complaints.parquet"


def main():
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            "Raw complaints file not found: {}".format(RAW_FILE)
        )

    BRONZE_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(RAW_FILE)

    if df.empty:
        raise ValueError("Raw complaints dataset is empty.")

    if df["complaint_id"].isna().any():
        raise ValueError("Complaint IDs cannot be null.")

    if df["complaint_id"].duplicated().any():
        raise ValueError("Duplicate complaint IDs found.")

    ingestion_time = datetime.now(timezone.utc).isoformat()

    df["ingested_at"] = ingestion_time
    df["source_file"] = RAW_FILE.name
    df["ingestion_date"] = datetime.now(timezone.utc).date().isoformat()

    df.to_parquet(
        BRONZE_FILE,
        engine="pyarrow",
        index=False,
    )

    print("=" * 55)
    print("BRONZE INGESTION COMPLETED")
    print("=" * 55)
    print("Source:", RAW_FILE)
    print("Destination:", BRONZE_FILE)
    print("Records ingested:", len(df))
    print("Columns:", len(df.columns))
    print("Metadata columns: ingested_at, source_file, ingestion_date")


if __name__ == "__main__":
    main()
