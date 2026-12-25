from collections import Counter


def build_evidence_summary(results):

    if not results:
        return "No relevant complaint records were retrieved."

    total = len(results)

    product_counts = Counter(item["product"] for item in results)
    issue_counts = Counter(item["issue"] for item in results)
    company_counts = Counter(item["company"] for item in results)
    sub_issue_counts = Counter(
        item.get("sub_issue", "Not provided") for item in results
    )

    lines = [
        f"Retrieved evidence summary: {total} complaint records.",
        "",
        "PRODUCT DISTRIBUTION:"
    ]

    for name, count in sorted(product_counts.items()):
        lines.append(f"- {name}: {count}")

    lines.extend(["", "ISSUE DISTRIBUTION:"])

    for name, count in sorted(issue_counts.items()):
        lines.append(f"- {name}: {count}")

    lines.extend(["", "COMPANY DISTRIBUTION:"])

    for name, count in sorted(company_counts.items()):
        lines.append(f"- {name}: {count}")

    lines.extend(["", "SUB-ISSUE METADATA DISTRIBUTION:"])

    for name, count in sorted(sub_issue_counts.items()):
        lines.append(f"- {name}: {count}")

    lines.extend(["", "ORIGINAL COMPLAINT NARRATIVES:"])

    for item in results:
        lines.append(
            f"- {item['complaint_id']} | "
            f"{item['company']} | "
            f"{item['complaint_text']}"
        )

    lines.extend([
        "",
        "LIMITATIONS:",
        "Counts describe only the retrieved records.",
        ("Sub-issue labels are metadata classifications, not proof "
        "of the actual cause of a complaint.")
    ])

    return "\n".join(lines)
