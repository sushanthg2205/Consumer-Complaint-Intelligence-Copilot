
from collections import Counter


def build_grounded_answer(question, retrieved_results):
    """
    Build a factual answer using original complaint narratives.

    Python controls all factual statements and counts.
    No LLM-generated assumptions are used.
    """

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
        "CUSTOMER-REPORTED EXPERIENCES:"
    ]

    for narrative, count in narrative_counts.most_common():
        lines.append(
            f"- {count} record(s): \"{narrative}\""
        )

    lines.extend([
        "",
        "LIMITATIONS:",
        "- These findings describe only the retrieved records.",
        "- The descriptions above are taken directly from the indexed narratives.",
        "- Structured metadata classifications are not treated as customer statements.",
        "- The narratives may not explain the underlying cause of each complaint."
    ])

    return "\n".join(lines)
