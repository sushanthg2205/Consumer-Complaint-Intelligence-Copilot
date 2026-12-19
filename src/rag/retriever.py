
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


INDEX_FILE = Path("data/search/faiss_index/complaints.index")
METADATA_FILE = Path("data/search/faiss_index/metadata.json")
MODEL_NAME = "all-MiniLM-L6-v2"


class ComplaintRetriever:

    def __init__(self):
        if not INDEX_FILE.exists() or not METADATA_FILE.exists():
            raise FileNotFoundError(
                "FAISS index or metadata is missing. Build the index first."
            )

        print("Loading embedding model...")
        self.model = SentenceTransformer(MODEL_NAME)

        print("Loading FAISS index...")
        self.index = faiss.read_index(str(INDEX_FILE))

        with open(METADATA_FILE, "r", encoding="utf-8") as file:
            self.metadata = json.load(file)

        if self.index.ntotal != len(self.metadata):
            raise ValueError(
                "FAISS index and metadata counts do not match."
            )

    def search(
        self,
        question,
        top_k=5,
        candidate_k=None,
        deduplicate=False,
        product=None,
        issue=None,
        company=None,
        state=None,
        strict_filters=False,
    ):

        if not question or not question.strip():
            raise ValueError("Search question cannot be empty.")

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        if candidate_k is None:
            candidate_k = top_k

        candidate_k = max(candidate_k, top_k)

        query_embedding = self.model.encode(
            [question],
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype="float32"
        )

        filters = {
            "product": product,
            "issue": issue,
            "company": company,
            "state": state,
        }

        filtering_enabled = any(
            value is not None for value in filters.values()
        )

        # Search the full index when metadata filters are requested.
        search_count = (
            self.index.ntotal
            if filtering_enabled
            else min(candidate_k, self.index.ntotal)
        )

        scores, indices = self.index.search(
            query_embedding,
            search_count,
        )

        results = []
        seen_narratives = set()

        for score, idx in zip(scores[0], indices[0]):

            if idx < 0:
                continue

            document = self.metadata[int(idx)]

            matches_filters = True

            for field, expected_value in filters.items():

                if expected_value is not None:
                    actual_value = str(
                        document.get(field, "")
                    ).strip().casefold()

                    if actual_value != expected_value.strip().casefold():
                        matches_filters = False
                        break

            if not matches_filters:
                continue

            narrative = document.get("text", "").strip()

            if not narrative:
                continue

            narrative_key = " ".join(
                narrative.casefold().split()
            )

            if deduplicate:
                if narrative_key in seen_narratives:
                    continue

                seen_narratives.add(narrative_key)

            results.append({
                "similarity_score": round(float(score), 4),
                "complaint_id": document["complaint_id"],
                "date_received": document.get("date_received", "Not provided"),
                "product": document.get("product", "Not provided"),
                "sub_product": document.get("sub_product", "Not provided"),
                "issue": document.get("issue", "Not provided"),
                "sub_issue": document.get("sub_issue", "Not provided"),
                "company": document.get("company", "Not provided"),
                "state": document.get("state", "Not provided"),
                "complaint_text": narrative,
            })

            if len(results) >= top_k:
                break

        # Strict mode returns only records matching every supplied filter.
        if strict_filters and filtering_enabled:
            return results

        return results


def main():

    retriever = ComplaintRetriever()

    question = "Customers complaining about incorrect credit card billing charges"

    results = retriever.search(
        question,
        top_k=5,
        candidate_k=50,
        deduplicate=True,
        product="Credit card",
        issue="Incorrect charges",
        strict_filters=True,
    )

    print("\nSEARCH QUESTION:")
    print(question)

    print("\nFILTERED RESULTS:", len(results))

    for number, result in enumerate(results, start=1):
        print(f"\nResult {number}")

        for key, value in result.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
