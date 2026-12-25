import re
from typing import ClassVar


class QueryRouter:
    """Route questions to approved analytics or retrieval tools."""

    GROUP_PATTERNS: ClassVar[dict] = {
        "company": r"\b(compan(?:y|ies)|firms?|banks?|lenders?)\b",
        "product": r"\b(products?|product types?)\b",
        "issue": r"\b(issues?|problems?|complaint types?)\b",
        "state": r"\b(states?|locations?)\b",
    }

    COUNT_PATTERN = (
        r"\b(how many|count|total|number of|"
        r"volume|quantity)\b"
    )

    TREND_PATTERN = (
        r"\b(monthly|month.by.month|over time|"
        r"trends?|time series|by month)\b"
    )

    RANKING_PATTERN = (
        r"\b(top|highest|most|rank|ranking|"
        r"largest|leading|frequent|common)\b"
    )

    NARRATIVE_PATTERN = (
        r"\b(examples?|samples?|narratives?|"
        r"stories|experiences?|customers? saying|"
        r"customers? experiencing|consumers? saying|"
        r"customers? report(?:ed|ing)?|"
        r"describe|explain|why|what happened)\b"
    )

    @staticmethod
    def normalize(question):
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        return " ".join(question.casefold().split())

    def detect_group(self, question):
        for group, pattern in self.GROUP_PATTERNS.items():
            if re.search(pattern, question):
                return group

        return None

    def route(self, question):
        q = self.normalize(question)

        group = self.detect_group(q)

        wants_count = bool(re.search(self.COUNT_PATTERN, q))
        wants_narratives = bool(
            re.search(self.NARRATIVE_PATTERN, q)
        )

        # Hybrid questions require exact counts and narratives.
        if wants_count and wants_narratives:
            return {
                "intent": "hybrid",
                "tool": "hybrid_search",
                "group_by": None,
            }

        if re.search(self.TREND_PATTERN, q):
            return {
                "intent": "monthly_trend",
                "tool": "monthly_trend",
                "group_by": None,
            }

        if group and re.search(self.RANKING_PATTERN, q):
            return {
                "intent": "ranking",
                "tool": "ranking",
                "group_by": group,
            }

        if wants_count:
            return {
                "intent": "count",
                "tool": "complaint_count",
                "group_by": None,
            }

        return {
            "intent": "narrative_search",
            "tool": "rag_search",
            "group_by": None,
        }


def main():
    router = QueryRouter()

    questions = [
        "How many personal loan complaints are there?",
        "Which company has the most complaints?",
        "Show monthly complaint trends",
        "Find complaints about vehicle loan repossession",
        "What are customers saying about credit cards?",
        (
            "How many personal loan complaints are about "
            "incorrect balances, and give examples?"
        ),
    ]

    print("=" * 60)
    print("COMPLAINT AGENT QUERY ROUTER")
    print("=" * 60)

    for question in questions:
        print("\nQUESTION:", question)
        print("ROUTING:", router.route(question))


if __name__ == "__main__":
    main()
