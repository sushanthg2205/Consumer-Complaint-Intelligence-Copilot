import json
from pathlib import Path

import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer


INPUT_FILE = Path("data/search/complaint_documents.parquet")
INDEX_DIR = Path("data/search/faiss_index")
INDEX_FILE = INDEX_DIR / "complaints.index"
METADATA_FILE = INDEX_DIR / "metadata.json"


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Documents not found: {INPUT_FILE}")

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(INPUT_FILE)

    texts = df["text"].fillna("").astype(str).tolist()

    if not texts:
        raise ValueError("No documents available for embedding.")

    print(f"Loading {len(texts)} complaint documents...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    dimension = embeddings.shape[1]

    print(f"Embedding shape: {embeddings.shape}")

    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_FILE))

    metadata = df[
        [
            "document_id",
            "complaint_id",
            "date_received",
            "product",
            "sub_product",
            "issue",
            "sub_issue",
            "company",
            "state",
            "text",
        ]
    ].to_dict(orient="records")

    with open(METADATA_FILE, "w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=2, default=str)

    print("=" * 55)
    print("FAISS VECTOR INDEX CREATED SUCCESSFULLY")
    print("=" * 55)
    print(f"Documents indexed: {index.ntotal}")
    print(f"Vector dimensions: {dimension}")
    print(f"Index file:        {INDEX_FILE}")
    print(f"Metadata file:     {METADATA_FILE}")


if __name__ == "__main__":
    main()
