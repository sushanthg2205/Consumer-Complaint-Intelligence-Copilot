"""Convert complaint agent results into UI-ready responses."""

from src.rag.answer_builder import (
    build_grounded_answer,
    build_hybrid_answer,
)
from src.rag.evidence_summary import build_evidence_summary


def build_agent_response(execution):
    """Normalize analytics and retrieval results for the UI."""

    question = execution["question"]
    result = execution["result"]
    tool = result["tool"]
    filters = execution.get("filters", {})

    response = {
        "question": question,
        "tool": tool,
        "filters": filters,
        "answer": "",
        "sources": [],
        "source_ids": [],
        "source_count": 0,
        "evidence_summary": "",
        "analytics": None,
    }

    if tool == "rag_search":
        sources = result.get("results", [])

        response["answer"] = build_grounded_answer(
            question, sources
        )

    elif tool == "hybrid_search":
        sources = result["retrieval"].get("results", [])

        response["answer"] = build_hybrid_answer(
            question, execution
        )

        response["analytics"] = result["analytics"]

    elif tool == "complaint_count":
        sources = []
        response["analytics"] = result

        total = result["total_complaints"]

        response["answer"] = (
            "Total matching complaint records: "
            f"{total:,}.\n\n"
            "This count is calculated from the full "
            "synthetic complaint dataset using the "
            "applied structured filters."
        )

    elif tool in ("ranking", "monthly_trend"):
        sources = []
        response["analytics"] = result

        if tool == "ranking":
            response["answer"] = (
                "Complaint ranking calculated using "
                "DuckDB analytics. View the results below."
            )
        else:
            response["answer"] = (
                "Monthly complaint trend calculated using "
                "DuckDB analytics. View the results below."
            )

    else:
        raise ValueError(f"Unsupported tool: {tool}")

    if sources:
        response["sources"] = sources
        response["source_count"] = len(sources)

        response["source_ids"] = [
            str(item["complaint_id"])
            for item in sources
            if item.get("complaint_id") is not None
        ]

        response["evidence_summary"] = (
            build_evidence_summary(sources)
        )

    return response
