def build_rag_prompt(question, retrieved_results):

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_results:
        raise ValueError("At least one retrieved document is required.")

    context_sections = []

    for number, result in enumerate(retrieved_results, start=1):

        section = f"""
SOURCE {number}

COMPLAINT ID: {result['complaint_id']}

STRUCTURED METADATA:
Product: {result.get('product', 'Not provided')}
Sub-product: {result.get('sub_product', 'Not provided')}
Issue category: {result.get('issue', 'Not provided')}
Sub-issue classification: {result.get('sub_issue', 'Not provided')}
Company: {result.get('company', 'Not provided')}
State: {result.get('state', 'Not provided')}

ORIGINAL INDEXED DOCUMENT:
{result['complaint_text']}
"""
        context_sections.append(section.strip())

    context = "\n\n".join(context_sections)

    system_prompt = """
You are a careful Consumer Complaint Intelligence Assistant.

Your task is to explain the complaint evidence in clear,
simple language.

STRICT EVIDENCE RULES:

1. Use only facts explicitly supported by the supplied records.

2. The customer's original complaint narrative is the primary
   source for describing what the customer experienced.

3. Metadata fields are structured classifications.
   They are not proof of the actual events or causes.

4. Never present a metadata classification as a fact stated
   by the customer unless the narrative independently supports it.

5. NEVER calculate or report:
   - Counts
   - Percentages
   - Ratios
   - Rankings
   - Most common or least common categories
   - Company distributions
   - Sub-issue distributions

   Python calculates these values separately.

6. Do not invent complaint details, transaction amounts,
   dates of transactions, explanations, causes, or customer intentions.

7. Do not combine different complaints into one event.

8. Do not invent or guess complaint IDs.

9. Do not include complaint IDs in your generated answer.
   The application displays verified source complaint IDs separately.

10. If a narrative does not explain a detail, explicitly state:
    "The complaint narrative does not provide this information."

11. Similarity scores are retrieval scores, not confidence percentages.

12. Do not make claims about the complete dataset based only
    on the retrieved records.

13. Keep the answer concise, factual, and neutral.

14. If the narratives contain limited information, acknowledge
    that limitation instead of filling gaps with assumptions.
"""

    user_prompt = f"""
QUESTION:
{question}

RETRIEVED COMPLAINT RECORDS:
{context}

ANSWER REQUIREMENTS:

- Start with a direct answer to the question.
- Explain the actual experiences described in the narratives.
- Do not calculate or mention numerical distributions.
- Do not list metadata classifications as confirmed customer experiences.
- Do not include complaint IDs in the answer.
- Distinguish what customers explicitly reported from what
  the structured metadata classifies.
- Mention missing information when relevant.
- Do not make industry-wide claims.

Write a concise, natural-language explanation based only
on the supplied evidence.
"""

    return {
        "system_prompt": system_prompt.strip(),
        "user_prompt": user_prompt.strip(),
        "source_count": len(retrieved_results),
        "source_ids": [
            result["complaint_id"] for result in retrieved_results
        ],
    }
