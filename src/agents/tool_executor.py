"""Execute approved complaint analytics and retrieval tools."""

from src.agents.query_router import QueryRouter
from src.analytics.analytics_tools import ComplaintAnalytics
from src.rag.query_filter_detector import detect_query_filters

PRODUCTS = [
    "Checking or savings account",
    "Credit card",
    "Mortgage",
    "Personal loan",
    "Vehicle loan",
]

ISSUES = [
    "Incorrect charges",
    "Incorrect balance",
    "Repossession",
    "Foreclosure",
    "Fraud or identity theft",
    "Payment processing",
    "Fees and charges",
    "Late fees",
    "Loan servicing",
    "Credit reporting",
    "Account access",
    "Collection practices",
    "Account management",
    "Closing an account",
    "Closing costs",
    "Deposits and withdrawals",
    "Escrow account",
    "Interest rate",
    "APR or interest rate",
    "Loan balance",
    "Loan modification",
    "Managing an account",
    "Billing disputes",
]


class ComplaintToolExecutor:
    """Route questions, detect filters and execute tools."""

    def __init__(self, analytics=None, retriever=None):
        self.router = QueryRouter()
        self.analytics = analytics
        self.retriever = retriever

    def _get_analytics(self):
        if self.analytics is None:
            self.analytics = ComplaintAnalytics()

        return self.analytics

    def _get_retriever(self):
        if self.retriever is None:
            from src.rag.retriever import ComplaintRetriever

            self.retriever = ComplaintRetriever()

        return self.retriever

    def _resolve_filters(self, question, filters=None):
        """Detect filters and apply explicit overrides."""

        explicit_filters = dict(filters or {})

        allowed_filters = {
            "product", "issue", "company", "state"
        }

        unknown = set(explicit_filters) - allowed_filters

        if unknown:
            raise ValueError(
                "Unsupported filters: {}".format(
                    ", ".join(sorted(unknown))
                )
            )

        product, issue = detect_query_filters(
            question,
            PRODUCTS,
            ISSUES,
        )

        resolved = {}

        if product is not None:
            resolved["product"] = product

        if issue is not None:
            resolved["issue"] = issue

        # Explicit filters take priority.
        resolved.update(explicit_filters)

        # None explicitly clears an automatically detected filter.
        return {
            key: value
            for key, value in resolved.items()
            if value is not None
        }

    def _execute_rag(self, question, resolved_filters, top_k):
        """Retrieve relevant complaint narratives."""

        results = self._get_retriever().search(
            question,
            top_k=top_k,
            candidate_k=50,
            deduplicate=True,
            strict_filters=True,
            **resolved_filters
        )

        return {
            "tool": "rag_search",
            "results": results,
            "filters": resolved_filters,
            "data_source": "faiss_index",
        }

    def execute(
        self,
        question,
        filters=None,
        top_k=5,
        limit=5,
    ):
        route = self.router.route(question)

        resolved_filters = self._resolve_filters(
            question,
            filters,
        )

        tool = route["tool"]

        if tool == "complaint_count":
            result = self._get_analytics().complaint_count(
                **resolved_filters
            )

        elif tool == "ranking":
            result = self._get_analytics().ranking(
                group_by=route["group_by"],
                limit=limit,
                **resolved_filters
            )

        elif tool == "monthly_trend":
            result = self._get_analytics().monthly_trend(
                **resolved_filters
            )

        elif tool == "rag_search":
            result = self._execute_rag(
                question,
                resolved_filters,
                top_k,
            )

        elif tool == "hybrid_search":
            # Exact count from the full matching dataset.
            analytics_result = (
                self._get_analytics().complaint_count(
                    **resolved_filters
                )
            )

            # Relevant narratives from semantic retrieval.
            retrieval_result = self._execute_rag(
                question,
                resolved_filters,
                top_k,
            )

            result = {
                "tool": "hybrid_search",
                "analytics": analytics_result,
                "retrieval": retrieval_result,
                "filters": resolved_filters,
            }

        else:
            raise ValueError(
                f"Unsupported tool: {tool}"
            )

        return {
            "question": question,
            "route": route,
            "filters": resolved_filters,
            "result": result,
        }


def main():
    executor = ComplaintToolExecutor()

    examples = [
        "How many personal loan complaints are there?",
        "Which company has the most complaints?",
        "Show monthly complaint trends",
        "Find complaints about incorrect credit card charges",
        (
            "How many personal loan complaints are about "
            "incorrect balances, and give examples?"
        ),
    ]

    for question in examples:
        response = executor.execute(question)

        print("\nQUESTION:", question)
        print("ROUTE:", response["route"])
        print("FILTERS:", response["filters"])

        result = response["result"]

        if result["tool"] == "hybrid_search":
            print("ANALYTICS:", result["analytics"])
            print(
                "RETRIEVED RECORDS:",
                len(result["retrieval"]["results"]),
            )
        else:
            print("RESULT:", result)


if __name__ == "__main__":
    main()
