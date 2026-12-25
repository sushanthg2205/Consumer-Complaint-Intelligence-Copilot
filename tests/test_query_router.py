import pytest

from src.agents.query_router import QueryRouter


@pytest.fixture
def router():
    return QueryRouter()


@pytest.mark.parametrize(
    "question,expected_tool,expected_group",
    [
        (
            "How many personal loan complaints are there?",
            "complaint_count",
            None,
        ),
        (
            "What is the total number of complaints?",
            "complaint_count",
            None,
        ),
        (
            "Which company has the most complaints?",
            "ranking",
            "company",
        ),
        (
            "Show top 5 products",
            "ranking",
            "product",
        ),
        (
            "What are the most common issues?",
            "ranking",
            "issue",
        ),
        (
            "Show top states by complaints",
            "ranking",
            "state",
        ),
        (
            "Show monthly complaint trends",
            "monthly_trend",
            None,
        ),
        (
            "Show complaints over time",
            "monthly_trend",
            None,
        ),
        (
            "Find complaints about incorrect credit card charges",
            "rag_search",
            None,
        ),
        (
            "What are customers saying about vehicle loan repossession?",
            "rag_search",
            None,
        ),
    ],
)
def test_route_questions(
    router,
    question,
    expected_tool,
    expected_group,
):
    result = router.route(question)

    assert result["tool"] == expected_tool
    assert result["group_by"] == expected_group


def test_empty_question(router):
    with pytest.raises(ValueError):
        router.route("   ")


def test_none_question(router):
    with pytest.raises(ValueError):
        router.route(None)


def test_case_insensitive_routing(router):
    result = router.route("SHOW TOP COMPANIES")

    assert result["tool"] == "ranking"
    assert result["group_by"] == "company"
