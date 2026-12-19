# Consumer Complaint Intelligence Copilot

## System Architecture and Technical Documentation

## 1. Project Overview

Consumer Complaint Intelligence Copilot is a data engineering and conversational RAG project designed to help users explore and understand consumer complaints.

The project demonstrates how raw complaint data can be ingested, transformed, validated, analyzed, indexed for semantic search, and presented through an interactive Streamlit application.

The current implementation uses a synthetic dataset of 1,000 CFPB-style complaint records. It is a local demonstration and does not represent actual CFPB statistics or a production AWS deployment.

## 2. Business Problem

Organizations receive large volumes of customer complaints. Reviewing them manually makes it difficult to:

- Identify recurring customer problems.
- Compare complaint trends across products and companies.
- Find complaints with similar descriptions.
- Explore complaint patterns using natural-language questions.
- Support decisions with relevant complaint evidence.

## 3. Proposed Solution

This project implements a data platform and conversational search application.

The solution includes:

1. Synthetic complaint data generation.
2. Bronze, Silver, and Gold data processing.
3. Data quality validation.
4. Search document preparation.
5. Text embeddings and FAISS vector indexing.
6. Semantic retrieval with metadata filtering.
7. Evidence-based deterministic answer generation.
8. Automatic product and issue detection.
9. Interactive Streamlit dashboard and chat interface.
10. Automated tests.

## 4. High-Level Architecture

```text
Synthetic Complaint Data
          |
          v
   Raw CSV Dataset
          |
          v
   Bronze Ingestion
          |
          v
   Bronze Parquet
          |
          v
 Silver Transformation
          |
          v
 Data Quality Validation
          |
          v
   Silver Parquet
          |
          +----------------------+
          |                      |
          v                      v
   Gold Analytics        Search Preparation
          |                      |
          v                      v
 Gold Parquet Tables     Complaint Documents
          |                      |
          v                      v
 Analytics Dashboard     Sentence Embeddings
                                 |
                                 v
                            FAISS Index
                                 |
                                 v
                         Semantic Retrieval
                                 |
                                 v
                       Evidence-Based Answers
                                 |
                                 v
                         Streamlit Application

## 5. Technology Stack

| Area | Technology |
|---|---|
| Programming | Python |
| Data processing | Pandas |
| Storage format | Parquet |
| Analytics | Python and SQL |
| Embeddings | Sentence Transformers |
| Embedding model | all-MiniLM-L6-v2 |
| Vector search | FAISS |
| Application | Streamlit |
| Testing | Pytest |
| Version control | Git and GitHub |

## 6. Data Engineering Pipeline

### Bronze Layer

- Reads raw complaint records from CSV.
- Adds ingestion metadata.
- Stores the ingested data in Parquet format.
- Preserves the source data for downstream processing.

### Silver Layer

- Cleans and standardizes complaint records.
- Validates required fields.
- Checks duplicate complaint IDs.
- Handles missing values.
- Produces validated Silver Parquet data.

### Gold Layer

Creates analytical datasets for:
- Product-level complaint analytics.
- Company-level complaint analytics.
- Issue-level complaint analytics.
- State-level complaint analytics.
- Monthly complaint analytics.
- Overall KPI summary.

## 7. Conversational RAG Architecture

### Document Preparation

The Silver dataset is converted into structured complaint documents containing complaint narratives and metadata.

### Embedding Generation

The Sentence Transformer model `all-MiniLM-L6-v2` converts complaint text into numerical vectors.

### Vector Indexing

FAISS stores the vectors and enables similarity-based retrieval.

### Semantic Retrieval

The retriever:
- Converts user questions into embeddings.
- Searches for semantically similar complaints.
- Supports product, issue, company, and state filtering.
- Removes duplicate narratives when deduplication is enabled.

### Answer Generation

The current application uses a deterministic Python answer builder to generate evidence-based responses from retrieved complaints. It does not currently use an LLM for answer generation.

## 8. Automatic Query Filter Detection

The application detects product and issue keywords in user questions.

For example:
- "Credit card incorrect charges" can identify Credit card and Incorrect charges.
- "Personal loan incorrect balance" can identify Personal loan and Incorrect balance.
- "Vehicle loan repossession" can identify Vehicle loan and Repossession.

Manual sidebar filters take priority over automatically detected filters.

## 9. Streamlit Application

The application provides:
- Complaint analytics and KPI summaries.
- Product and issue filtering.
- Natural-language complaint search.
- Retrieved complaint evidence.
- Evidence-based generated responses.

## 10. Testing

The automated test suite contains 40 tests covering:
- Data pipeline transformations.
- Data validation.
- Prompt building.
- Query filter detection.
- Answer generation.
- RAG pipeline behavior.
- Semantic retrieval.

Latest recorded test result: 40 passed.

## 11. AWS Integration Roadmap

The project is designed with a future AWS integration roadmap:

| AWS Service | Planned Responsibility |
|---|---|
| Amazon S3 | Data lake storage |
| AWS Lambda | Event-driven processing |
| AWS Step Functions | Pipeline orchestration |
| Amazon Bedrock | Potential LLM-based answer generation |
| Amazon SNS | Notifications |
| Amazon EventBridge | Event routing |
| Amazon CloudWatch | Monitoring |

These services are planned integrations, not currently deployed components.

## 12. Current Limitations

- Uses synthetic complaint data.
- Runs as a local demonstration.
- Uses FAISS for local vector search.
- Uses deterministic Python answer generation instead of an LLM.
- AWS deployment is not yet implemented.

## 13. Future Improvements

- Integrate an LLM for grounded answer generation.
- Deploy data storage and processing on AWS.
- Add automated pipeline orchestration.
- Introduce monitoring and alerting.
- Improve retrieval evaluation and answer quality.
- Add CI/CD deployment workflows.

---
