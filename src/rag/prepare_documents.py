
import json
from pathlib import Path

import pandas as pd


INPUT_FILE = Path("data/silver/consumer_complaints.parquet")
OUTPUT_DIR = Path("data/search")

OUTPUT_PARQUET = OUTPUT_DIR / "complaint_documents.parquet"
OUTPUT_JSONL = OUTPUT_DIR / "complaint_documents.jsonl"


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Silver data not found: {INPUT_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(INPUT_FILE)

    required_columns = [
        "complaint_id",
        "date_received",
        "product",
        "sub_product",
        "issue",
        "sub_issue",
        "company",
        "state",
        "complaint_text",
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    documents = []

    for _, row in df.iterrows():
        complaint_text = str(row["complaint_text"]).strip()

        if not complaint_text or complaint_text.lower() == "nan":
            continue

        metadata = {
            "complaint_id": str(row["complaint_id"]),
            "date_received": str(row["date_received"]),
            "product": str(row["product"]),
            "sub_product": str(row["sub_product"]),
            "issue": str(row["issue"]),
            "sub_issue": str(row["sub_issue"]),
            "company": str(row["company"]),
            "state": str(row["state"]),
        }

        # Keep original customer narrative separate from metadata.
        documents.append({
            "document_id": metadata["complaint_id"],
            "text": complaint_text,
            **metadata,
        })

    if not documents:
        raise ValueError("No valid complaint documents were created.")

    output_df = pd.DataFrame(documents)

    output_df.to_parquet(OUTPUT_PARQUET, index=False)

    with open(OUTPUT_JSONL, "w", encoding="utf-8") as file:
        for document in documents:
            file.write(json.dumps(document, ensure_ascii=False) + "\n")

    print("=" * 55)
    print("COMPLAINT DOCUMENT PREPARATION COMPLETE")
    print("=" * 55)
    print(f"Source records:       {len(df)}")
    print(f"Searchable documents: {len(documents)}")
    print(f"Parquet output:       {OUTPUT_PARQUET}")
    print(f"JSONL output:         {OUTPUT_JSONL}")

    print("\nFIRST DOCUMENT:")
    print(f"Complaint ID: {output_df.iloc[0]['complaint_id']}")
    print(f"Product: {output_df.iloc[0]['product']}")
    print(f"Company: {output_df.iloc[0]['company']}")
    print(f"Original narrative: {output_df.iloc[0]['text']}")


if __name__ == "__main__":
    main()
