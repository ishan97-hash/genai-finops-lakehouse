# GenAI FinOps Lakehouse

An end-to-end data lakehouse project for ingesting, processing, and analyzing
LLM API usage logs with a focus on **cost monitoring**, **anomaly detection**, and
**risk classification**.

The system simulates production-style GenAI application telemetry and applies
modern data engineering patterns across ingestion, transformation, validation,
and orchestration.

---

## 🔍 Problem Statement

As organizations deploy GenAI applications at scale, monitoring:
- API usage
- Cost spikes
- Security and compliance risks

becomes critical.

This project demonstrates how a **FinOps-style analytics pipeline** can be built
to track LLM usage, detect anomalies, and classify high-risk behavior using a
lakehouse architecture.

---

## 🏗️ Architecture Overview

**Pipeline Flow:**

Log Generator
↓
Kinesis (Streaming Ingestion)
↓
Bronze Layer (Raw Logs)
↓
Silver Layer (Cleaned & Enriched)
↓
Data Quality + Anomaly Detection
↓
Gold Layer (Aggregated Analytics)
↓
LLM-Based Risk Classification

---

## ⚙️ Core Components

### 1. Streaming Ingestion (Bronze Layer)
- Deterministic LLM API log generator (Python)
- Streaming ingestion via AWS Kinesis
- Partitioning by application ID
- At-least-once delivery semantics
- Raw logs persisted to object storage

### 2. Silver Layer Transformation
- Schema normalization and enrichment
- Cost computation per request
- Time-based aggregation
- Removal of malformed records

### 3. Data Quality Checks
- Schema validation
- Null and range checks
- Volume sanity checks
- Fail-fast validation before downstream processing

### 4. Anomaly Detection
- Statistical detection of abnormal cost spikes
- Daily cost baseline comparison
- Flagging of anomalous applications and dates

### 5. Gold Layer Analytics
- Daily cost summaries
- Application-level spend metrics
- Model usage distribution
- Business-ready analytical datasets

### 6. LLM-Based Risk Classification
- Uses an LLM to classify anomalous usage
- Labels include:
  - Cost Risk
  - Security Risk
  - Benign Usage
- Demonstrates AI-assisted governance workflows

---

## 🛠️ Orchestration (Apache Airflow)

This project includes a **Dockerized Apache Airflow setup** to orchestrate the
end-to-end pipeline:

- Bronze ingestion
- Silver transformation
- Data quality validation
- Gold aggregation
- Risk classification

Airflow runtime state (metadata DB, logs) is intentionally excluded from version
control to ensure portability. The DAG definitions and Docker configuration are
provided for reproducible setup.

---

## 🧱 Infrastructure as Code

- AWS resources provisioned using Terraform
- Modular and reproducible infrastructure
- Designed to mirror real-world cloud deployments

---

## 🧰 Tech Stack

- **Python** (Pandas, NumPy)
- **Apache Airflow** (Dockerized)
- **AWS** (Kinesis, S3)
- **Terraform**
- **LLMs (OpenAI API)** for classification
- **Parquet** for analytical storage

---

## 📌 Project Status

This project is designed as a **portfolio-grade data engineering system**
demonstrating modern patterns in:
- Streaming ingestion
- Lakehouse modeling
- Data quality enforcement
- AI-assisted analytics
- Orchestration and infrastructure automation