import pytest

from src.agents.tool_executor import ComplaintToolExecutor


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "How many personal loan complaints are there?",
            {"product": "Personal loan"},
        ),
        (
            "Find incorrect credit card charges",
            {
                "product": "Credit card",
                "issue": "Incorrect charges",
            },
        ),
        (
            "Find vehicle loan repossession complaints",
            {
                "product": "Vehicle loan",
                "issue": "Repossession",
            },
        ),
        (
            "Which company has the most complaints?",
            {},
        ),
    ],
)
def test_automatic_filters(question, expected):
    executor = ComplaintToolExecutor()

    assert executor._resolve_filters(question) == expected


def test_explicit_filter_overrides_detection():
    executor = ComplaintToolExecutor()

    result = executor._resolve_filters(
        "How many personal loan complaints are there?",
        filters={"product": "Mortgage"},
    )

    assert result == {"product": "Mortgage"}


def test_explicit_company_and_state():
    executor = ComplaintToolExecutor()

    result = executor._resolve_filters(
        "How many personal loan complaints are there?",
        filters={
            "company": "Crescent Capital",
            "state": "California",
        },
    )

    assert result == {
        "product": "Personal loan",
        "company": "Crescent Capital",
        "state": "California",
    }


def test_explicit_none_clears_detected_filter():
    executor = ComplaintToolExecutor()

    result = executor._resolve_filters(
        "How many personal loan complaints are there?",
        filters={"product": None},
    )

    assert result == {}


def test_invalid_filter_rejected():
    executor = ComplaintToolExecutor()

    with pytest.raises(ValueError, match="Unsupported filters"):
        executor.execute(
            "How many complaints are there?",
            filters={"unknown": "value"},
        )
