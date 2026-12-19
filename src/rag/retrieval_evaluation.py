
from collections import Counter

from src.rag.retriever import ComplaintRetriever


def calculate_duplicate_rate(results):
    """
    Calculate the percentage of retrieved records
    containing duplicate complaint narratives.
    """

    if not results:
        return 0.0

    narratives = [
        " ".join(
            result["complaint_text"].lower().split()
        )
        for result in results
    ]

    unique_narratives = len(set(narratives))
    total_records = len(narratives)

    duplicate_records = total_records - unique_narratives

    return round(
        (duplicate_records / total_records) * 100,
        2
    )


def calculate_product_accuracy(results, expected_product):
    """
    Check whether all retrieved records match
    the requested product filter.
    """

    if not results:
        return 0.0

    matching = sum(
        1 for result in results
        if result["product"].strip().lower()
        == expected_product.strip().lower()
    )

    return round(
        (matching / len(results)) * 100,
        2
    )


def calculate_issue_accuracy(results, expected_issue):
    """
    Check whether all retrieved records match
    the requested issue filter.
    """

    if not results:
        return 0.0

    matching = sum(
        1 for result in results
        if result["issue"].strip().lower()
        == expected_issue.strip().lower()
    )

    return round(
        (matching / len(results)) * 100,
        2
    )


def evaluate_retrieval():

    retriever = ComplaintRetriever()

    test_cases = [
        {
            "name": "Credit card incorrect charges",
            "question": (
                "What problems are customers reporting "
                "about incorrect credit card charges?"
            ),
            "product": "Credit card",
            "issue": "Incorrect charges",
        },
        {
            "name": "Personal loan balance",
            "question": (
                "What problems are customers reporting "
                "about incorrect loan balances?"
            ),
            "product": "Personal loan",
            "issue": "Incorrect balance",
        },
        {
            "name": "Vehicle loan repossession",
            "question": (
                "What problems are customers reporting "
                "about vehicle repossession?"
            ),
            "product": "Vehicle loan",
            "issue": "Repossession",
        },
    ]

    all_results = []

    print("=" * 65)
    print("CONSUMER COMPLAINT RAG RETRIEVAL EVALUATION")
    print("=" * 65)

    for test in test_cases:

        results = retriever.search(
            question=test["question"],
            top_k=5,
            candidate_k=50,
            product=test["product"],
            issue=test["issue"],
            deduplicate=False,
        )

        product_accuracy = calculate_product_accuracy(
            results,
            test["product"]
        )

        issue_accuracy = calculate_issue_accuracy(
            results,
            test["issue"]
        )

        duplicate_rate = calculate_duplicate_rate(
            results
        )

        print(f"\nTEST: {test['name']}")
        print("-" * 65)

        print("Question:", test["question"])
        print("Expected product:", test["product"])
        print("Expected issue:", test["issue"])
        print("Retrieved records:", len(results))

        print(
            "Product filter accuracy:",
            f"{product_accuracy}%"
        )

        print(
            "Issue filter accuracy:",
            f"{issue_accuracy}%"
        )

        print(
            "Duplicate narrative rate:",
            f"{duplicate_rate}%"
        )

        if results:

            print("\nRetrieved complaint IDs:")

            for result in results:
                print(
                    result["complaint_id"],
                    "|",
                    result["product"],
                    "|",
                    result["issue"],
                    "|",
                    result["similarity_score"],
                )

        all_results.append({
            "name": test["name"],
            "retrieved": len(results),
            "product_accuracy": product_accuracy,
            "issue_accuracy": issue_accuracy,
            "duplicate_rate": duplicate_rate,
        })

    print("\n" + "=" * 65)
    print("OVERALL EVALUATION SUMMARY")
    print("=" * 65)

    for result in all_results:

        print(
            f"{result['name']}: "
            f"Product={result['product_accuracy']}%, "
            f"Issue={result['issue_accuracy']}%, "
            f"Duplicates={result['duplicate_rate']}%"
        )

    if all_results:

        average_product = sum(
            item["product_accuracy"]
            for item in all_results
        ) / len(all_results)

        average_issue = sum(
            item["issue_accuracy"]
            for item in all_results
        ) / len(all_results)

        average_duplicates = sum(
            item["duplicate_rate"]
            for item in all_results
        ) / len(all_results)

        print("\nAverage product filter accuracy:",
              f"{average_product:.2f}%")

        print("Average issue filter accuracy:",
              f"{average_issue:.2f}%")

        print("Average duplicate narrative rate:",
              f"{average_duplicates:.2f}%")

    print("\nEvaluation completed.")


if __name__ == "__main__":
    evaluate_retrieval()
