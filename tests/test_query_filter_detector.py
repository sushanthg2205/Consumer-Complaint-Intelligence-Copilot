import pytest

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


@pytest.mark.parametrize(
    "question, expected_product, expected_issue",
    [
        (
            "Customers complaining about incorrect credit card charges",
            "Credit card",
            "Incorrect charges",
        ),
        (
            "Customers complaining about incorrect personal loan balances",
            "Personal loan",
            "Incorrect balance",
        ),
        (
            "Customers complaining about unfair vehicle loan repossession",
            "Vehicle loan",
            "Repossession",
        ),
    ],
)
def test_detects_product_and_issue(
    question,
    expected_product,
    expected_issue,
):
    result = detect_query_filters(question, PRODUCTS, ISSUES)

    assert result == (expected_product, expected_issue)


def test_ambiguous_product_returns_none():
    question = "Customers have problems with their loans"

    detected_product, detected_issue = detect_query_filters(
        question, PRODUCTS, ISSUES
    )

    assert detected_product is None
    assert detected_issue is None


def test_ambiguous_issue_returns_none():
    question = "Customers are complaining about account problems"

    detected_product, detected_issue = detect_query_filters(
        question, PRODUCTS, ISSUES
    )

    assert detected_product is None
    assert detected_issue is None


def test_unrelated_question_returns_none():
    question = "What is the weather today?"

    assert detect_query_filters(question, PRODUCTS, ISSUES) == (None, None)


def test_detection_is_case_insensitive():
    question = "CUSTOMERS COMPLAINING ABOUT INCORRECT CREDIT CARD CHARGES"

    result = detect_query_filters(question, PRODUCTS, ISSUES)

    assert result == ("Credit card", "Incorrect charges")


def test_unavailable_product_is_not_detected():
    question = "Customers complaining about incorrect credit card charges"

    available_products = ["Personal loan"]

    result = detect_query_filters(
        question, available_products, ISSUES
    )

    assert result == (None, "Incorrect charges")


def test_unavailable_issue_is_not_detected():
    question = "Customers complaining about incorrect credit card charges"

    available_issues = ["Repossession"]

    result = detect_query_filters(
        question, PRODUCTS, available_issues
    )

    assert result == ("Credit card", None)
