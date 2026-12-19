
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from src.rag.rag_pipeline import ConsumerComplaintRAG
from src.rag.query_filter_detector import detect_query_filters


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Consumer Complaint Intelligence Copilot",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# LOAD RAG PIPELINE
# --------------------------------------------------

@st.cache_resource
def load_rag():
    return ConsumerComplaintRAG(top_k=5)


# --------------------------------------------------
# LOAD FILTER OPTIONS FROM SILVER DATA
# --------------------------------------------------

@st.cache_data
def load_filter_options():

    silver_file = (
        PROJECT_ROOT
        / "data"
        / "silver"
        / "consumer_complaints.parquet"
    )

    if not silver_file.exists():
        raise FileNotFoundError(
            f"Silver dataset not found: {silver_file}"
        )

    df = pd.read_parquet(
        silver_file,
        columns=["product", "issue"]
    )

    products = sorted(
        df["product"].dropna().unique().tolist()
    )

    issues = sorted(
        df["issue"].dropna().unique().tolist()
    )

    return {
        "products": ["All"] + products,
        "issues": ["All"] + issues
    }


# --------------------------------------------------
# AUTOMATIC PRODUCT AND ISSUE DETECTION
# --------------------------------------------------

# --------------------------------------------------
# DISPLAY RETRIEVED COMPLAINT EVIDENCE
# --------------------------------------------------

def display_sources(sources):

    if not sources:
        st.info("No complaint evidence was retrieved.")
        return

    st.subheader("Retrieved Complaint Evidence")

    st.caption(
        "Original complaint records retrieved by FAISS. "
        "Similarity scores measure retrieval similarity, "
        "not answer confidence."
    )

    for number, source in enumerate(sources, start=1):

        title = (
            f"{number}. {source['complaint_id']} | "
            f"{source['product']} | "
            f"Similarity: {source['similarity_score']}"
        )

        with st.expander(title):

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Complaint ID:**",
                    source["complaint_id"]
                )

                st.write(
                    "**Date received:**",
                    source.get("date_received")
                )

                st.write(
                    "**Product:**",
                    source["product"]
                )

                st.write(
                    "**Sub-product:**",
                    source.get("sub_product")
                )

                st.write(
                    "**Issue:**",
                    source["issue"]
                )

                st.write(
                    "**Sub-issue:**",
                    source.get("sub_issue")
                )

            with col2:

                st.write(
                    "**Company:**",
                    source["company"]
                )

                st.write(
                    "**State:**",
                    source["state"]
                )

                st.write(
                    "**Retrieval similarity:**",
                    source["similarity_score"]
                )

            st.markdown("**Original complaint text:**")

            st.write(source["complaint_text"])


# --------------------------------------------------
# DISPLAY PYTHON EVIDENCE SUMMARY
# --------------------------------------------------

def display_evidence_summary(summary):

    if not summary:
        return

    st.subheader("Deterministic Evidence Summary")

    st.caption(
        "Calculated by Python from retrieved records. "
        "Counts describe only these retrieved records, "
        "not the entire complaint dataset."
    )

    with st.expander(
        "View Python evidence analysis",
        expanded=True
    ):

        st.text(summary)


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("Consumer Complaint Intelligence Copilot")

st.caption(
    "Complaint analysis using Python, FAISS, "
    "Sentence Transformers and deterministic answer generation"
)

st.info(
    "Demo environment: This application uses 1,000 synthetic "
    "consumer complaint records. Results do not represent actual "
    "industry statistics."
)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a page",
    ["AI Complaint Copilot", "About Project"]
)


# --------------------------------------------------
# AI COMPLAINT COPILOT PAGE
# --------------------------------------------------

if page == "AI Complaint Copilot":

    st.header("Ask Consumer Complaint Questions")

    st.write(
        "Ask questions about billing disputes, loan complaints, "
        "company issues and consumer experiences."
    )

    # LOAD FILTER OPTIONS

    try:

        filter_options = load_filter_options()

        st.sidebar.divider()

        st.sidebar.subheader("Complaint Filters")

        selected_product = st.sidebar.selectbox(
            "Filter by Product",
            options=filter_options["products"],
            index=0,
            key="product_filter"
        )

        selected_issue = st.sidebar.selectbox(
            "Filter by Issue",
            options=filter_options["issues"],
            index=0,
            key="issue_filter"
        )

        deduplicate = st.sidebar.checkbox(
            "Remove duplicate narratives",
            value=True,
            key="deduplicate_filter",
            help=(
                "When enabled, repeated complaint narratives "
                "are removed from retrieved results."
            )
        )

    except Exception as error:

        st.error(
            f"Unable to load complaint filters: {error}"
        )

        st.stop()

    # CONVERT ALL TO NONE

    product_filter = (
        None if selected_product == "All"
        else selected_product
    )

    issue_filter = (
        None if selected_issue == "All"
        else selected_issue
    )

    # CURRENT SIDEBAR SELECTION

    st.sidebar.divider()

    st.sidebar.subheader("Current Selection")

    st.sidebar.write(
        f"**Product:** {selected_product}"
    )

    st.sidebar.write(
        f"**Issue:** {selected_issue}"
    )

    st.sidebar.write(
        f"**Deduplication:** {deduplicate}"
    )

    # INITIALIZE CHAT HISTORY

    if "messages" not in st.session_state:

        st.session_state.messages = []

    # DISPLAY PREVIOUS CONVERSATION

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("filter_info"):

                st.caption(
                    message["filter_info"]
                )

            if message.get("evidence_summary"):

                display_evidence_summary(
                    message["evidence_summary"]
                )

            if message.get("sources"):

                st.caption(
                    "Source complaint IDs: "
                    + ", ".join(message["sources"])
                )

            if message.get("evidence"):

                display_sources(
                    message["evidence"]
                )

    # CHAT INPUT

    question = st.chat_input(
        "Example: What problems are customers reporting about credit cards?"
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Retrieving complaints and preparing evidence..."
                ):

                    rag = load_rag()

                    # AUTOMATIC FILTER DETECTION

                    detected_product, detected_issue = (
                        detect_query_filters(
                            question,
                            products=filter_options["products"],
                            issues=filter_options["issues"]
                        )
                    )

                    # MANUAL FILTERS TAKE PRIORITY

                    effective_product_filter = (
                        product_filter
                        if product_filter is not None
                        else detected_product
                    )

                    effective_issue_filter = (
                        issue_filter
                        if issue_filter is not None
                        else detected_issue
                    )

                    # EXECUTE RAG PIPELINE

                    result = rag.ask(
                        question=question,
                        product=effective_product_filter,
                        issue=effective_issue_filter,
                        deduplicate=deduplicate
                    )

                # DISPLAY ANSWER

                st.subheader("Grounded Answer (Python)")

                st.markdown(result["answer"])

                st.caption(
                    f"Answer method: {result['model']} | "
                    f"Retrieved records: {result['source_count']}"
                )

                # ACTUAL FILTERS USED

                actual_product = (
                    effective_product_filter
                    if effective_product_filter
                    else "All"
                )

                actual_issue = (
                    effective_issue_filter
                    if effective_issue_filter
                    else "All"
                )

                product_detection = (
                    "Manual"
                    if product_filter is not None
                    else "Automatic"
                    if detected_product is not None
                    else "Not detected"
                )

                issue_detection = (
                    "Manual"
                    if issue_filter is not None
                    else "Automatic"
                    if detected_issue is not None
                    else "Not detected"
                )

                filter_info = (
                    f"Product filter: {actual_product} "
                    f"({product_detection}) | "
                    f"Issue filter: {actual_issue} "
                    f"({issue_detection}) | "
                    f"Deduplication: {deduplicate}"
                )

                st.caption(filter_info)

                # EVIDENCE SUMMARY

                evidence_summary = result.get(
                    "evidence_summary",
                    ""
                )

                display_evidence_summary(
                    evidence_summary
                )

                # SOURCE IDS

                source_ids = result.get(
                    "source_ids",
                    []
                )

                if source_ids:

                    st.caption(
                        "Source complaint IDs: "
                        + ", ".join(source_ids)
                    )

                # ORIGINAL EVIDENCE

                sources = result.get(
                    "sources",
                    []
                )

                display_sources(sources)

                # SAVE ASSISTANT RESPONSE

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": result["answer"],

                    "filter_info": filter_info,

                    "evidence_summary": evidence_summary,

                    "sources": source_ids,

                    "evidence": sources

                })

            except Exception as error:

                st.error(
                    f"Unable to generate answer: {error}"
                )


# --------------------------------------------------
# ABOUT PROJECT PAGE
# --------------------------------------------------

elif page == "About Project":

    st.header("About This Project")

    st.markdown("""
    ### Business Problem

    Financial institutions receive large volumes of consumer
    complaints. Understanding recurring issues and finding relevant
    complaint records can be difficult.

    ### Technical Solution

    This project demonstrates a local data engineering and
    retrieval-augmented generation architecture.

    ### Technologies

    - Python
    - Pandas
    - PyArrow
    - Parquet
    - Bronze, Silver and Gold data layers
    - DuckDB SQL analytics
    - Sentence Transformers
    - FAISS vector search
    - Streamlit
    - Optional Ollama experimentation

    ### Data Engineering Pipeline

    Raw CSV → Bronze → Silver → Gold

    ### Retrieval and Answer Pipeline

    User Question
    → Automatic Product and Issue Detection
    → FAISS Vector Retrieval
    → Metadata Filtering
    → Python Evidence Summary
    → Grounded Python Answer

    ### Metadata Filtering

    Users can filter complaint retrieval by:

    - Product
    - Issue

    Manual sidebar selections take priority.
    When a filter is set to "All", the application attempts
    automatic detection using explicit question keywords.

    ### Reliability Design

    Python calculates evidence summaries from retrieved records.

    The answer builder uses original complaint narratives
    instead of inventing customer statements.

    Original complaint records are displayed so users can
    verify the supporting evidence.

    ### Important Limitation

    The current dataset contains synthetic demonstration records.
    It is not actual CFPB complaint data.

    Retrieved-record counts must not be interpreted as
    industry-wide statistics.

    Automatic filter detection uses predefined keywords.
    It is not a trained AI classification model and may not
    identify ambiguous or differently worded questions correctly.

    The current answer-generation flow uses deterministic Python.
    It does not use an LLM to generate the displayed answer.
    """)
