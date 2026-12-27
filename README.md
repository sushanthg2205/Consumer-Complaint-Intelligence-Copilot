# Consumer Complaint Intelligence Copilot

An end-to-end AI Data Engineering and conversational analytics platform that transforms synthetic consumer complaint data into structured insights and evidence-grounded responses.

The platform combines Medallion Architecture, DuckDB analytics, FAISS semantic search, Sentence Transformers, deterministic agent orchestration and Streamlit.

## Business Problem

Financial institutions receive complaints across multiple financial products. Analysts need to identify recurring issues, compare companies, monitor complaint trends and investigate relevant consumer narratives.

Traditional reporting can answer structured questions, but investigating complaint narratives often requires manual searching.

This project brings both capabilities into a unified conversational interface.

## Key Features

- Reproducible synthetic complaint data generation.
- Bronze, Silver and Gold data engineering pipeline.
- Data quality validation and transformation.
- DuckDB-powered structured analytics.
- Semantic complaint retrieval using FAISS.
- Automatic product and issue filter detection.
- Deterministic query routing and tool execution.
- Hybrid analytics and narrative retrieval.
- Evidence-grounded answer generation.
- Interactive Streamlit dashboard with charts and supporting records.
- Automated unit and integration testing.

## Technology Stack

| Category | Technology |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Analytical Database | DuckDB |
| Storage | CSV, Parquet |
| Data Architecture | Bronze, Silver, Gold |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Search | FAISS |
| Agent Orchestration | Python-based query router and tool executor |
| Application | Streamlit |
| Testing | Pytest |
| Code Quality | Ruff |
| Version Control | Git, GitHub |
| Future Cloud Integration | AWS |

## Dataset

The project uses a reproducible synthetic consumer complaint dataset inspired by the structure of financial complaint records.

It is not an official CFPB dataset and does not represent actual financial industry statistics.

| Dataset characteristic | Value |
|---|---:|
| Complaint records | 1,000 |
| Unique complaint IDs | 1,000 |
| Companies | 10 |
| Financial products | 5 |
| States | 15 |
| Unique complaint narratives | 402 |
| Monthly reporting periods | 24 |
| Embedding dimensions | 384 |

### Financial Products

- Checking or savings account
- Credit card
- Mortgage
- Personal loan
- Vehicle loan

### Example Complaint Issues

- Incorrect balance
- Loan balance
- Incorrect charges
- Repossession

## System Architecture

```mermaid
flowchart TD
    A[Synthetic Complaint Data] --> B[Bronze Ingestion]
    B --> C[Silver Transformation]
    C --> D[Gold Analytics]
    D --> E[DuckDB Analytics Tools]
    C --> F[Document Preparation]
    F --> G[Sentence Transformer Embeddings]
    G --> H[FAISS Vector Index]
    I[User Question] --> J[Streamlit Interface]
    J --> K[Query Router]
    K --> L[Tool Executor]
    L --> E
    L --> M[Complaint Retriever]
    H --> M
    E --> N[Agent Response Formatter]
    M --> N
    N --> O[Grounded Answer and Evidence]
    O --> J
```

## Data Engineering Pipeline

### Raw Layer

Generates and stores synthetic complaint records containing structured attributes and complaint narratives.

### Bronze Layer

Ingests raw complaint data and adds ingestion metadata.

### Silver Layer

Cleans, standardizes and validates complaint records.

Validation includes:

- Required field checks.
- Complaint ID uniqueness.
- Duplicate detection.
- Data standardization.

### Gold Layer

Produces aggregated datasets for business analytics.

Analytical dimensions include:

- Product
- Company
- Issue
- State
- Month

### Search Layer

Prepares complaint documents, generates embeddings and builds a local FAISS index for semantic retrieval.

## Agent Architecture

The agent provides a unified interface for structured analytics and unstructured complaint search.

### 1. Query Router

Identifies the appropriate workflow based on the user's question.

| Query type | Purpose |
|---|---|
| Count | Calculate complaint totals |
| Ranking | Rank companies or other dimensions |
| Monthly trend | Analyze complaint volume over time |
| RAG search | Retrieve relevant complaint narratives |
| Hybrid search | Combine analytical results with narrative evidence |

### 2. Tool Executor

Executes the selected analytics or retrieval workflow.

Responsibilities include:

- Automatic product and issue filter detection.
- Manual filter overrides.
- DuckDB analytics execution.
- FAISS complaint retrieval.
- Hybrid analytics and retrieval.
- Lazy initialization of analytics and retrieval components.

### 3. Agent Response Formatter

Converts tool results into a consistent response structure for the application.

The response includes the question, selected tool, filters, answer, sources, evidence summary and analytical results where applicable.

### 4. Grounded Answer Generation

The current implementation uses deterministic Python answer-building logic.

It does not require an external LLM API to generate answers.

## Semantic Search and RAG

The retrieval workflow uses Sentence Transformers and FAISS.

1. Prepare complaint narratives as searchable documents.
2. Generate 384-dimensional embeddings using all-MiniLM-L6-v2.
3. Build the FAISS vector index.
4. Detect relevant filters from the user's question.
5. Retrieve semantically similar complaint records.
6. Apply narrative deduplication when enabled.
7. Generate a grounded response and evidence summary.
8. Display supporting records in Streamlit.

The application supports product and issue filters, automatic filter detection and optional duplicate narrative removal.

## Hybrid Intelligence

Hybrid queries combine structured analytics with semantic retrieval.

Example:

"How many personal loan complaints involve incorrect balances, and show examples?"

The analytics tool calculates the matching complaint count, while the retrieval tool returns relevant complaint narratives.

This separates exact analytical results from illustrative narrative evidence.

Retrieved examples are not treated as the entire population of matching complaints.

## Example Questions

### Complaint Counts

- How many complaints are related to personal loans?
- How many credit card complaints are there?

### Rankings

- Which company has the most complaints?
- Rank companies by complaint volume.

### Monthly Trends

- Show monthly complaint trends.
- Which month had the highest complaint volume?

### Semantic Search

- Find complaints about incorrect credit card charges.
- Show complaints involving vehicle repossession.

### Hybrid Analytics and Search

- How many personal loan complaints involve incorrect balances? Show examples.
- Analyze vehicle loan complaints involving repossession and show relevant narratives.

## Streamlit Dashboard

The application provides:

- Conversational complaint intelligence.
- Product and issue filters.
- Automatic query filter detection.
- Narrative deduplication.
- Complaint analytics and rankings.
- Monthly trend visualizations.
- Supporting complaint records.
- Evidence summaries.
- Agent response inspection.
- Conversation history and clearing controls.
- About Project information.

## Verified Project Results

The current synthetic development dataset produces the following results.

| Metric | Result |
|---|---:|
| Total complaints | 1,000 |
| Companies | 10 |
| Products | 5 |
| States | 15 |
| Timely responses | 512 |
| Untimely responses | 488 |
| Timely response rate | 51.2% |
| Consumer disputed | 485 |
| Personal loan complaints | 203 |
| Personal loan incorrect balance complaints | 39 |
| Duplicate complaint IDs | 0 |
| Missing required Silver values | 0 |
| Automated tests passed | 94 |

These results describe synthetic development data, not real-world financial industry performance.

## Project Structure

```text
Consumer-Complaint-Intelligence-Copilot/
├── app/
│   └── streamlit_app.py
├── src/
│   ├── agents/
│   │   ├── agent_response.py
│   │   ├── query_router.py
│   │   └── tool_executor.py
│   ├── analytics/
│   │   ├── analytics_tools.py
│   │   └── sql_analytics.py
│   ├── generators/
│   │   └── generate_complaints.py
│   ├── ingestion/
│   │   └── bronze_ingestion.py
│   ├── etl/
│   │   ├── silver_transformation.py
│   │   └── gold_transformation.py
│   └── rag/
│       ├── answer_builder.py
│       ├── answer_generator.py
│       ├── build_vector_index.py
│       ├── evidence_summary.py
│       ├── prepare_documents.py
│       ├── prompt_builder.py
│       ├── query_filter_detector.py
│       ├── rag_pipeline.py
│       ├── retrieval_evaluation.py
│       └── retriever.py
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── search/
├── tests/
├── ARCHITECTURE.md
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Generated datasets and vector indexes are excluded from Git and can be recreated locally.

## Installation and Setup

### Prerequisites

- Python 3.8 (tested environment: Python 3.8.10)
- Git
- Ubuntu or WSL
- Internet access for dependency and embedding model downloads

### 1. Clone the Repository

```bash
git clone https://github.com/sushanthg2205/Consumer-Complaint-Intelligence-Copilot.git
cd Consumer-Complaint-Intelligence-Copilot
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Generate Synthetic Data

```bash
python -m src.generators.generate_complaints
```

### 5. Run the Medallion Pipeline

```bash
python -m src.ingestion.bronze_ingestion
python -m src.etl.silver_transformation
python -m src.etl.gold_transformation
```

### 6. Prepare Search Documents

```bash
python -m src.rag.prepare_documents
```

### 7. Build the FAISS Index

```bash
python -m src.rag.build_vector_index
```

The embedding model may need to be downloaded on the first run.

### 8. Launch the Application

```bash
python -m streamlit run app/streamlit_app.py
```

Open the local URL displayed in the terminal.

### 9. Run Automated Tests

```bash
python -m pytest -q
```

Latest verified result:

```text
94 passed in 48.89s
```

## Testing Coverage

Automated tests cover:

- Data pipeline transformations.
- Query filter detection.
- Complaint retrieval.
- RAG pipeline behavior.
- Answer and prompt building.
- DuckDB analytics tools.
- Query routing.
- Tool execution.
- Automatic analytics filters.
- Hybrid agent workflows.
- Agent response formatting.

## Evidence and Response Reliability

The application distinguishes between:

- Exact counts calculated from structured data.
- Aggregated analytics.
- Retrieved complaint narratives.
- Evidence summaries based on retrieved records.

Narrative examples are not presented as exhaustive results. Metadata labels are not treated as facts stated by consumers in their narratives.

## AWS Integration Roadmap

The current implementation runs locally without requiring an AWS account.

The following integrations are planned enhancements, not deployed services.

| AWS Service | Planned Purpose |
|---|---|
| Amazon S3 | Raw and processed data storage |
| AWS Glue | Data catalog and ETL integration |
| AWS Lambda | Event-driven processing |
| AWS Step Functions | Pipeline orchestration |
| Amazon Athena | Serverless analytical queries |
| Amazon OpenSearch | Managed search and retrieval |
| Amazon Bedrock | LLM-based response generation |
| Amazon SNS | Notifications |
| Amazon CloudWatch | Monitoring and logging |
| AWS IAM | Access management |

## Current Limitations

- Uses synthetic data rather than official production complaint records.
- Uses local DuckDB and FAISS.
- Query routing is deterministic and rule-based.
- Answer generation uses deterministic Python logic rather than an external LLM.
- Retrieval quality depends on the embedding model and dataset.
- AWS services are not currently deployed.

## Future Enhancements

- Integrate real public consumer complaint data.
- Expand narrative diversity and retrieval evaluation.
- Add LLM-powered generation with grounding controls.
- Deploy the data pipeline on AWS.
- Add scheduled orchestration and monitoring.
- Implement CI/CD workflows.
- Expand automated data quality checks.

## Documentation

See [ARCHITECTURE.md](ARCHITECTURE.md) for technical architecture and implementation details.

---

## Project Screenshots

### 1. Dashboard Overview

![Dashboard Overview](screenshots/01-dashboard-overview.png)

### 2. Product Complaint Ranking

![Product Ranking](screenshots/02-product-ranking.png)

### 3. Monthly Complaint Trends

![Monthly Complaint Trends](screenshots/03-monthly-complaint-trends.png)

### 4. Personal Loan Issue Ranking

![Personal Loan Issue Ranking](screenshots/04-personal-loan-issue-ranking.png)

### 5. Personal Loan Complaint Evidence

![Personal Loan Complaint Evidence](screenshots/05-personal-loan-complaint-evidence.png)

### 6. Credit Card Complaint Evidence

![Credit Card Complaint Evidence](screenshots/06-credit-card-complaint-evidence.png)

## Author

**Sushanth Gundati**

GitHub: [@sushanthg2205](https://github.com/sushanthg2205)
