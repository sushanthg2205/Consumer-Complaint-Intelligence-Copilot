
# Consumer Complaint Intelligence Copilot

### Conversational RAG and Data Engineering Platform

An AI-assisted consumer complaint analytics platform that transforms complaint data into structured insights and enables users to search historical complaints through a conversational Retrieval-Augmented Generation (RAG) interface.

The project demonstrates an end-to-end data engineering workflow using Python, SQL, Parquet, FAISS, sentence-transformer embeddings, and Streamlit, with an AWS-based architecture planned for future integration.

---

## Project Overview

Financial institutions receive large volumes of consumer complaints across products such as credit cards, personal loans, mortgages, and vehicle loans.

Analyzing these complaints manually can make it difficult to identify recurring issues, understand complaint trends, and retrieve relevant historical cases.

This project addresses that challenge through a structured data pipeline, analytics layer, semantic search engine, and interactive dashboard.

## Key Features

- **Data Generation:** Creates a reproducible synthetic dataset of 1,000 consumer complaints.
- **Bronze Ingestion:** Loads raw complaint data and adds ingestion metadata.
- **Silver Transformation:** Cleans, standardizes, and validates complaint records.
- **Gold Analytics:** Generates product, company, issue, state, and monthly analytics.
- **Semantic Search:** Uses Sentence Transformers and FAISS for similarity-based complaint retrieval.
- **Conversational RAG:** Produces evidence-based responses using retrieved complaint records.
- **Automatic Query Filters:** Detects product and issue categories from natural-language questions.
- **Interactive Dashboard:** Provides a Streamlit interface for analytics and complaint exploration.
- **Automated Testing:** Includes unit and integration tests for core functionality.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Storage | CSV, Parquet |
| Data Engineering | Bronze, Silver, Gold architecture |
| Semantic Search | Sentence Transformers, FAISS |
| Embedding Model | all-MiniLM-L6-v2 |
| Application | Streamlit |
| Testing | Pytest |
| Version Control | Git, GitHub |
| Planned Cloud Platform | AWS |

---

## Dataset

The project currently uses a **synthetic CFPB-style dataset containing 1,000 complaint records**.

The dataset is generated locally for development and testing. It is not an official CFPB dataset and does not represent actual consumer complaint statistics.

Dataset characteristics:

- 1,000 complaint records
- 1,000 unique complaint IDs
- 10 companies
- 5 financial product categories
- 15 states
- 25 product-and-issue combinations
- 402 unique complaint narratives
- No missing values in the generated raw dataset


## Data Engineering Architecture

The project follows a Medallion-style data architecture.

```mermaid
flowchart TD
    A[Synthetic Complaint CSV] --> B[Bronze Ingestion]
    B --> C[Bronze Parquet]
    C --> D[Silver Transformation]
    D --> E[Silver Parquet]
    E --> F[Gold Transformation]
    F --> G[Gold Analytics Tables]
    E --> H[Document Preparation]
    H --> I[Sentence Transformer Embeddings]
    I --> J[FAISS Vector Index]
    J --> K[Complaint Retrieval]
    K --> L[Evidence-Based Answer Builder]
    L --> M[Streamlit Application]
```

### Pipeline Layers

| Layer | Responsibility |
|---|---|
| Raw | Stores generated complaint data in CSV format |
| Bronze | Ingests source data and adds ingestion metadata |
| Silver | Cleans, standardizes, and validates records |
| Gold | Produces aggregated analytics datasets |
| Search | Prepares complaint documents and builds the FAISS index |

## Conversational RAG Workflow

1. User enters a natural-language question.
2. The application detects relevant product and issue filters when possible.
3. The query is converted into an embedding using Sentence Transformers.
4. FAISS retrieves semantically similar complaint records.
5. Optional filters and narrative deduplication refine the results.
6. The evidence summary is generated from retrieved records.
7. A deterministic Python answer builder creates a response grounded in the retrieved evidence.
8. The application displays the answer and supporting complaint records.

**Important implementation detail:** The current answer-generation component uses deterministic Python logic. It does not currently use an external LLM to generate answers.

## Project Results

The current synthetic development dataset produces the following analytics:

| Metric | Result |
|---|---:|
| Total complaints | 1,000 |
| Companies | 10 |
| Products | 5 |
| States | 15 |
| Timely responses | 512 |
| Untimely responses | 488 |
| Consumer disputed | 485 |

Data quality validation results:

- 1,000 unique complaint IDs.
- Zero duplicate complaint IDs.
- Zero missing required values in the Silver dataset.
- Data quality validation passed.

These results describe the generated development dataset, not real-world financial industry performance.

## Testing

The project includes automated tests for:

- Data pipeline transformations.
- RAG answer building.
- Evidence and prompt building.
- Query filter detection.
- Complaint retrieval.
- RAG pipeline integration.

Latest test result:

**40 tests passed.**

Run the test suite:

```bash
python -m pytest -v
```


## Installation and Setup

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
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Generate the Dataset

```bash
python -m src.generators.generate_complaints
```

### 5. Run the Data Engineering Pipeline

```bash
python -m src.ingestion.bronze_ingestion
python -m src.etl.silver_transformation
python -m src.etl.gold_transformation
```

### 6. Prepare the RAG Documents and Vector Index

```bash
python -m src.rag.prepare_documents
python -m src.rag.build_vector_index
```

### 7. Launch the Streamlit Application

```bash
streamlit run app/streamlit_app.py
```

Open the local URL displayed in your terminal to access the application.

### 8. Run Automated Tests

```bash
python -m pytest -v
```

---

## AWS Integration Roadmap

The project is designed with a future AWS integration path.

| AWS Service | Planned Purpose |
|---|---|
| Amazon S3 | Store raw and processed complaint data |
| AWS Glue | Data catalog and ETL integration |
| AWS Lambda | Event-driven processing |
| AWS Step Functions | Orchestrate pipeline workflows |
| Amazon Bedrock | Potential LLM-based answer generation |
| Amazon SNS | Notifications |
| Amazon CloudWatch | Monitoring and logging |
| AWS IAM | Access management |

These are planned integrations. The current working implementation runs locally and does not claim to be deployed on AWS.

## Current Limitations

- Uses synthetic complaint data rather than official production data.
- Uses a local FAISS index.
- Answer generation is deterministic Python logic rather than LLM-based generation.
- AWS integrations are documented as future enhancements.
- The current dataset is intended for development and demonstration.

## Future Enhancements

- Integrate Amazon S3 for scalable data storage.
- Implement AWS Glue and Step Functions orchestration.
- Add Amazon Bedrock for LLM-powered response generation.
- Introduce automated data quality monitoring.
- Add CI/CD deployment workflows.
- Evaluate retrieval quality using a larger and more diverse dataset.

## Documentation

For detailed technical documentation, architecture decisions, pipeline design, and implementation details, see [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Author

**Sushanth Gundati**

GitHub: [@sushanthg2205](https://github.com/sushanthg2205)
