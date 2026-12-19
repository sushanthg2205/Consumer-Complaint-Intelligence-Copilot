
from src.rag.retriever import ComplaintRetriever
from src.rag.evidence_summary import build_evidence_summary
from src.rag.answer_builder import build_grounded_answer


class ConsumerComplaintRAG:
    """
    End-to-end Consumer Complaint RAG pipeline.

    Flow:
    Question -> FAISS Retrieval
             -> Optional Metadata Filtering
             -> Python Evidence Summary
             -> Python Grounded Answer
    """

    def __init__(self, top_k=5):
        self.top_k = top_k
        self.retriever = ComplaintRetriever()

    def ask(
        self,
        question,
        product=None,
        issue=None,
        company=None,
        state=None,
        deduplicate=True,
    ):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Retrieve relevant complaint records
        retrieved_results = self.retriever.search(
            question,
            top_k=self.top_k,
            candidate_k=50,
            deduplicate=deduplicate,
            product=product,
            issue=issue,
            company=company,
            state=state,
        )

        # Step 2: Generate deterministic evidence summary
        evidence_summary = build_evidence_summary(
            retrieved_results
        )

        # Step 3: Generate factual answer using Python
        answer = build_grounded_answer(
            question,
            retrieved_results
        )

        return {
            "question": question,
            "answer": answer,
            "evidence_summary": evidence_summary,
            "source_count": len(retrieved_results),
            "source_ids": [
                item["complaint_id"]
                for item in retrieved_results
            ],
            "sources": retrieved_results,
            "model": "Python Deterministic Answer Builder"
        }
