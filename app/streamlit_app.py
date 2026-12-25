import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from src.agents.agent_response import build_agent_response
from src.agents.tool_executor import ComplaintToolExecutor

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Consumer Complaint Intelligence Copilot",
    page_icon="📊",
    layout="wide",
)


# --------------------------------------------------
# LOAD AGENT
# --------------------------------------------------

@st.cache_resource
def load_agent():
    return ComplaintToolExecutor()


# --------------------------------------------------
# LOAD FILTER OPTIONS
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
        columns=["product", "issue"],
    )

    return {
        "products": ["All"] + sorted(
            df["product"].dropna().unique().tolist()
        ),
        "issues": ["All"] + sorted(
            df["issue"].dropna().unique().tolist()
        ),
    }


# --------------------------------------------------
# COMPLAINT EVIDENCE
# --------------------------------------------------

def display_sources(sources):
    if not sources:
        return

    st.subheader("Retrieved Complaint Evidence")

    st.caption(
        "Similarity scores measure retrieval similarity, "
        "not answer confidence."
    )

    for number, source in enumerate(sources, start=1):
        title = "{}. {} | {}".format(
            number,
            source.get("complaint_id", "Unknown"),
            source.get("product", "Unknown"),
        )

        with st.expander(title):
            col1, col2 = st.columns(2)

            with col1:
                st.write(
                    "**Complaint ID:**",
                    source.get("complaint_id"),
                )
                st.write(
                    "**Date received:**",
                    source.get("date_received"),
                )
                st.write(
                    "**Product:**",
                    source.get("product"),
                )
                st.write(
                    "**Sub-product:**",
                    source.get("sub_product"),
                )
                st.write(
                    "**Issue:**",
                    source.get("issue"),
                )
                st.write(
                    "**Sub-issue:**",
                    source.get("sub_issue"),
                )

            with col2:
                st.write(
                    "**Company:**",
                    source.get("company"),
                )
                st.write(
                    "**State:**",
                    source.get("state"),
                )
                st.write(
                    "**Retrieval similarity:**",
                    source.get("similarity_score"),
                )

            st.markdown("**Original complaint text:**")
            st.write(source.get("complaint_text", ""))


# --------------------------------------------------
# EVIDENCE SUMMARY
# --------------------------------------------------

def display_evidence_summary(summary):
    if not summary:
        return

    with st.expander("Python evidence analysis"):
        st.caption(
            "These statistics describe only the retrieved "
            "records, not the full dataset."
        )
        st.text(summary)


# --------------------------------------------------
# COMPLAINT COUNT KPI
# --------------------------------------------------

def display_count(analytics):
    total = analytics.get("total_complaints", 0)

    st.metric(
        label="Total matching complaints",
        value=f"{total:,}",
    )


# --------------------------------------------------
# RANKING CHART AND TABLE
# --------------------------------------------------

def display_ranking(analytics):
    results = analytics.get("results", [])
    group_by = analytics.get("group_by")

    if not results or not group_by:
        st.info("No ranking results found.")
        return

    df = pd.DataFrame(results)

    if group_by not in df.columns:
        st.warning("Ranking dimension is missing.")
        return

    if "total_complaints" not in df.columns:
        st.warning("Complaint counts are missing.")
        return

    df = df.sort_values(
        "total_complaints",
        ascending=False,
        kind="stable",
    ).reset_index(drop=True)

    df[group_by] = df[group_by].fillna("Unknown").astype(str)

    dimension_label = group_by.replace("_", " ").title()

    leader = df.iloc[0]

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            f"Leading {dimension_label}",
            str(leader[group_by]),
        )

    with col2:
        st.metric(
            "Complaints for leading group",
            "{:,}".format(int(leader["total_complaints"])),
        )

    st.subheader(
        f"Complaint Ranking by {dimension_label}"
    )

    chart_data = df.set_index(group_by)[["total_complaints"]]

    st.bar_chart(
        chart_data,
        use_container_width=True,
    )

    st.subheader("Ranked Results")

    table = df.copy()
    table.insert(0, "Rank", range(1, len(table) + 1))

    table = table.rename(columns={
        group_by: dimension_label,
        "total_complaints": "Total Complaints",
    })

    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
    )


# --------------------------------------------------
# MONTHLY TREND CHART AND TABLE
# --------------------------------------------------

def display_monthly_trend(analytics):
    results = analytics.get("results", [])

    if not results:
        st.info("No monthly trend results found.")
        return

    df = pd.DataFrame(results)

    required_columns = {"year_month", "total_complaints"}

    if not required_columns.issubset(df.columns):
        st.warning("Monthly trend columns are missing.")
        return

    df["year_month"] = pd.to_datetime(
        df["year_month"],
        format="%Y-%m",
        errors="coerce",
    )

    df = df.dropna(subset=["year_month"])
    df = df.sort_values("year_month")

    if df.empty:
        st.info("No valid monthly dates found.")
        return

    total = int(df["total_complaints"].sum())

    peak = df.loc[df["total_complaints"].idxmax()]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Complaints in trend", f"{total:,}")

    with col2:
        st.metric("Months represented", len(df))

    with col3:
        st.metric(
            "Peak complaint month",
            peak["year_month"].strftime("%b %Y"),
            help="Month with the highest complaint count.",
        )

    st.subheader("Monthly Complaint Trend")

    chart_data = df.set_index("year_month")[["total_complaints"]]

    st.line_chart(
        chart_data,
        use_container_width=True,
    )

    st.caption(
        "The trend includes months with matching records "
        "and valid received dates."
    )

    with st.expander("View monthly trend table"):
        table = df.copy()

        table["year_month"] = (
            table["year_month"].dt.strftime("%Y-%m")
        )

        table = table.rename(columns={
            "year_month": "Month",
            "total_complaints": "Total Complaints",
        })

        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
        )


# --------------------------------------------------
# ANALYTICS PRESENTATION
# --------------------------------------------------

def display_analytics(analytics):
    if not analytics:
        return

    tool = analytics.get("tool")

    if tool == "complaint_count":
        display_count(analytics)

    elif tool == "ranking":
        display_ranking(analytics)

    elif tool == "monthly_trend":
        display_monthly_trend(analytics)

    with st.expander("Raw DuckDB analytics details"):
        st.json(analytics)


# --------------------------------------------------
# UNIFIED RESPONSE DISPLAY
# --------------------------------------------------

def display_response(response):
    tool = response["tool"]
    analytics = response.get("analytics")

    # Present analytics before the narrative answer.
    display_analytics(analytics)

    # For count and hybrid routes, the KPI already
    # displays the exact count.
    if tool == "hybrid_search":
        st.subheader("Complaint Narrative Analysis")

    st.markdown(response["answer"])

    st.caption(
        "Execution tool: {} | Retrieved records: {}".format(
            tool,
            response["source_count"],
        )
    )

    filters = response.get("filters", {})

    if filters:
        filter_text = " | ".join(
            f"{key.title()}: {value}"
            for key, value in sorted(filters.items())
        )

        st.caption("Applied filters: " + filter_text)

    else:
        st.caption("Applied filters: None")

    display_evidence_summary(
        response.get("evidence_summary")
    )

    source_ids = response.get("source_ids", [])

    if source_ids:
        st.caption(
            "Source complaint IDs: " + ", ".join(source_ids)
        )

    display_sources(response.get("sources", []))


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("Consumer Complaint Intelligence Copilot")

st.caption(
    "Python | DuckDB | FAISS | Sentence Transformers | "
    "Hybrid Complaint Agent"
)

st.info(
    "Demo environment: This application uses 1,000 synthetic "
    "consumer complaint records. Results do not represent "
    "actual industry statistics."
)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a page",
    ["AI Complaint Copilot", "About Project"],
)


# --------------------------------------------------
# AI COMPLAINT COPILOT
# --------------------------------------------------

if page == "AI Complaint Copilot":
    st.header("Ask Consumer Complaint Questions")

    st.write(
        "Ask for complaint counts, rankings, monthly trends, "
        "customer narratives, or analytics with examples."
    )

    try:
        filter_options = load_filter_options()

    except Exception as error:  # noqa: BLE001
        st.error(f"Unable to load filters: {error}")
        st.stop()

    st.sidebar.divider()
    st.sidebar.subheader("Complaint Filters")

    selected_product = st.sidebar.selectbox(
        "Filter by Product",
        options=filter_options["products"],
        key="product_filter",
    )

    selected_issue = st.sidebar.selectbox(
        "Filter by Issue",
        options=filter_options["issues"],
        key="issue_filter",
    )

    manual_filters = {}

    if selected_product != "All":
        manual_filters["product"] = selected_product

    if selected_issue != "All":
        manual_filters["issue"] = selected_issue

    st.sidebar.divider()
    st.sidebar.subheader("Current Selection")

    st.sidebar.write("**Product:**", selected_product)
    st.sidebar.write("**Issue:**", selected_issue)

    st.sidebar.caption(
        "All allows automatic detection from the question. "
        "Narrative retrieval removes duplicate narratives."
    )

    if st.sidebar.button("Clear chat history"):
        st.session_state.messages = []

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous chat messages.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                display_response(message["response"])
            else:
                st.markdown(message["content"])

    question = st.chat_input(
        "Ask a complaint analytics or narrative question..."
    )

    if question and question.strip():
        st.session_state.messages.append({
            "role": "user",
            "content": question,
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner(
                    "Routing question and executing tools..."
                ):
                    agent = load_agent()

                    execution = agent.execute(
                        question=question,
                        filters=manual_filters,
                        top_k=5,
                        limit=5,
                    )

                    response = build_agent_response(execution)

                display_response(response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "response": response,
                })

            except Exception as error:  # noqa: BLE001
                st.error(
                    f"Unable to generate answer: {error}"
                )


# --------------------------------------------------
# ABOUT PROJECT
# --------------------------------------------------

elif page == "About Project":
    st.header("About This Project")

    st.markdown("""
### Business Problem

Financial institutions need to understand complaint volumes,
identify recurring issues and inspect supporting consumer
narratives.

### Technical Solution

This project combines structured analytics and semantic
retrieval through a deterministic complaint agent.

### Data Engineering Pipeline

Raw CSV → Bronze → Silver → Gold

### Agent Architecture

User Question → Query Router → Tool Executor

- DuckDB: complaint counts, rankings and monthly trends.
- FAISS: semantic retrieval of complaint narratives.
- Hybrid search: exact structured counts plus narrative evidence.

### Business Intelligence

- Complaint count KPI cards
- Ranking charts and tables
- Monthly complaint trend charts
- Hybrid analytics and narrative evidence
- Raw analytics inspection

### Technologies

- Python
- Pandas and PyArrow
- Parquet
- DuckDB
- FAISS
- Sentence Transformers
- Streamlit

### Metadata Filtering

Manual sidebar filters take priority over automatically
detected product and issue filters.

Narrative retrieval removes duplicate narratives.

### Reliability

Analytics counts are calculated from structured records.
Narrative answers use retrieved complaint text.

Retrieved examples are not a complete population and
similarity scores are not confidence scores.

### Important Limitations

- The dataset contains synthetic demonstration records.
- It is not actual CFPB complaint data.
- Routing and automatic filter detection use predefined rules.
- Ambiguous questions may require more explicit wording.
- The displayed answers use deterministic Python rather
  than LLM-generated text.
""")
