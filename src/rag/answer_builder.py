"""Build grounded answers from analytics and retrieved narratives."""

from collections import Counter


def build_grounded_answer(question, retrieved_results):
    """Build an answer using original complaint narratives."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_results:
        return "No relevant complaint records were found."

    narratives = []

    for result in retrieved_results:
        narrative = result.get("complaint_text", "")

        if narrative and narrative.strip():
            narratives.append(narrative.strip())

    if not narratives:
        return (
            "Relevant complaint records were retrieved, "
            "but they do not contain usable complaint narratives."
        )

    narrative_counts = Counter(narratives)
    total_records = len(retrieved_results)
    records_with_narratives = len(narratives)

    lines = [
        f"Based on the {total_records} retrieved complaint records:",
        "",
        f"{records_with_narratives} records contain an original complaint narrative.",
        "",
        "CUSTOMER-REPORTED EXPERIENCES:",
    ]

    for narrative, count in narrative_counts.most_common():
        lines.append(
            f'- {count} record(s): "{narrative}"'
        )

    lines.extend([
        "",
        "LIMITATIONS:",
        "- These findings describe only the retrieved records.",
        ("- The descriptions above are taken directly from "
        "the indexed narratives."),
        ("- Structured metadata classifications are not "
        "treated as customer statements."),
        ("- The narratives may not explain the underlying "
        "cause of each complaint."),
    ])

    return "\n".join(lines)


def build_hybrid_answer(question, execution):
    """Combine an exact analytics count with narrative evidence."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    result = execution["result"]

    if result.get("tool") != "hybrid_search":
        raise ValueError("Expected a hybrid_search result.")

    analytics = result["analytics"]
    retrieval = result["retrieval"]

    total = analytics["total_complaints"]
    filters = execution.get("filters", {})
    records = retrieval.get("results", [])

    lines = [
        "COMPLAINT ANALYTICS",
        "",
        f"Total matching complaint records: {total:,}",
    ]

    if filters:
        lines.extend([
            "",
            "APPLIED FILTERS:",
        ])

        for key, value in sorted(filters.items()):
            lines.append(f"- {key.title()}: {value}")

    lines.extend([
        "",
        "Source: DuckDB Silver complaint dataset.",
        "",
        "CUSTOMER NARRATIVE EVIDENCE",
        "",
        f"Retrieved records: {len(records)}",
        "",
        build_grounded_answer(question, records),
        "",
        "INTERPRETATION:",
        ("- The total is calculated from the full dataset "
        "matching the applied filters."),
        ("- Retrieved narratives are supporting examples, "
        "not the complete complaint population."),
        ("- The count reflects the structured filters, "
        "not every possible meaning of the question."),
        "- The dataset contains synthetic complaint records.",
    ])

    return "\n".join(lines)
