# 🚀 Enterprise RAG System for SEC Filings

> A production-style Retrieval-Augmented Generation (RAG) system for analyzing, comparing, and querying multi-year SEC 10-K filings using semantic search, vector databases, and large language models.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![React](https://img.shields.io/badge/React-Frontend-blue)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-orange)
![FAISS](https://img.shields.io/badge/FAISS-VectorDB-red)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue)

---
<img width="1536" height="1024" alt="Enterprise-rag" src="https://github.com/user-attachments/assets/2148a5c8-f307-453b-b114-50b0291d7042" />

# 📖 Project Overview

While following discussions around major technology companies and potential future IPO candidates such as SpaceX, I became interested in how investors, analysts, and researchers evaluate companies before making investment decisions.

One of the richest sources of information available is the **SEC Form 10-K**, which contains detailed information regarding:

- Business strategy
- Financial performance
- Competitive landscape
- Supply chain risks
- Artificial intelligence initiatives
- Cybersecurity concerns
- Regulatory challenges
- Future business outlook

However, SEC filings often contain hundreds of pages, making manual analysis extremely time-consuming.

This project was built to answer a simple question:

> **Can we build an AI system capable of understanding, searching, comparing, and explaining thousands of pages of SEC filings using natural language?**

The result is an end-to-end **Enterprise Retrieval-Augmented Generation (RAG) System** capable of semantic search, company comparison, trend analysis, and source-grounded answer generation.

---

# ✨ Features

### 🔍 Semantic Search

- Natural language querying over SEC filings
- OpenAI embedding-based semantic retrieval
- Source-grounded answer generation

### 🏢 Multi-Company Support

Supports filings from:

| Company | Ticker |
|---------|---------|
| Apple | AAPL |
| Microsoft | MSFT |
| NVIDIA | NVDA |
| Amazon | AMZN |
| Meta | META |
| Alphabet | GOOGL |
| Tesla | TSLA |
| Netflix | NFLX |
| Salesforce | CRM |
| Oracle | ORCL |

---

### 📊 Company Comparison

Example:

```text
Compare AI-related risks discussed by Microsoft, Meta, and NVIDIA.
```

---

### 📈 Trend Analysis

Example:

```text
How have Apple's supply chain risks changed from 2023 to 2025?
```

---

### 📚 Source-Cited Responses

Example:

```text
Apple relies heavily on component suppliers
[AAPL_10-K_2025 | chunk_0037]
```

---

### ⚡ Retrieval Optimization

Implemented:

- Query expansion
- Company-aware retrieval
- Multi-company retrieval
- Trend-aware retrieval
- Source attribution

---

# 🏗️ Architecture

```text
                    SEC EDGAR
                         │
                         ▼
                 SEC Filing Download
                         │
                         ▼
                  Data Processing
                         │
                         ▼
                    Chunking
                         │
                         ▼
                 OpenAI Embeddings
                         │
                         ▼
                    FAISS Index
                         │
                         ▼
──────────────────────────────────────

User Question
        │
        ▼
Automatic Company Detection
        │
        ▼
Query Expansion
        │
        ▼
FAISS Semantic Retrieval
        │
        ▼
Company Filtering
        │
        ▼
Multi-Year / Multi-Company Retrieval
        │
        ▼
Evidence Selection
        │
        ▼
Source-Cited Prompt Construction
        │
        ▼
GPT-4o Mini
        │
        ▼
React Frontend
```

---

# 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| Frontend | React, Vite |
| Backend | FastAPI |
| Programming Language | Python |
| LLM | OpenAI GPT-4o Mini |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Database | FAISS |
| Data Processing | NumPy |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |
| Data Source | SEC EDGAR |

---

# 📂 Dataset

### Source

- SEC EDGAR Database

### Companies Included

- Apple (AAPL)
- Microsoft (MSFT)
- NVIDIA (NVDA)
- Amazon (AMZN)
- Meta (META)
- Alphabet (GOOGL)
- Tesla (TSLA)
- Netflix (NFLX)
- Salesforce (CRM)
- Oracle (ORCL)

### Dataset Statistics

- 30+ SEC 10-K filings
- Multi-year financial reports (2023–2026)
- 10 Fortune 500 technology companies
- Thousands of document chunks indexed

---

# 🔍 Retrieval Pipeline

## Initial Pipeline

```text
Question
    ↓
Embedding
    ↓
FAISS Search
    ↓
LLM
```

---

## Final Retrieval Pipeline

```text
Question
     ↓
Automatic Company Detection
     ↓
Query Expansion
     ↓
Embedding Generation
     ↓
FAISS Semantic Search
     ↓
Company Filtering
     ↓
Multi-Year Retrieval
     ↓
Multi-Company Retrieval
     ↓
Evidence Selection
     ↓
Source-Cited Prompt Construction
     ↓
GPT-4o Mini
```

---

# 🚀 Retrieval Improvements

### Query Expansion

Examples:

```text
competition
    ↓
competitors
competitive factors
market share
pricing pressure
```

```text
supply chain
    ↓
suppliers
alternative source
manufacturing partners
capacity constraints
```

---

### Company-Aware Retrieval

Restricts retrieval to company-specific filings.

---

### Multi-Company Retrieval

Retrieves evidence independently for each company during comparison tasks.

---

### Trend Retrieval

Retrieves evidence across multiple filing years.

---

### Source Attribution

Every generated answer includes filing-level and chunk-level citations.

---

# 📊 Evaluation Framework

Built a custom evaluation pipeline measuring:

- Retrieval accuracy
- Keyword coverage
- Retrieval latency
- Comparison performance
- Trend analysis performance
- Failure analysis

---

## Benchmark Results

| Metric | Result |
|---------|---------|
| Evaluation Questions | 75 |
| Accuracy | 100% |
| Average Keyword Score | 77.3% |

---

## Stress Testing Results

| Metric | Result |
|---------|---------|
| Stress Test Questions | 10 |
| Accuracy | 100% |
| Average Keyword Score | 87.5% |

---

# 🐳 Running Locally

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/enterprise-rag.git
cd enterprise-rag
```

Run using Docker:

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:5173
```

Backend:

```text
http://localhost:8000
```

API Documentation:

```text
http://localhost:8000/docs
```

---

# 📁 Project Structure

```text
enterprise-rag/

backend/
frontend/
docker/
scripts/

data/
├── raw/
├── processed/
├── embeddings/
└── vector_store/

docker-compose.yml
README.md
```

---

# 💡 Key Learnings

This project provided hands-on experience with:

- Retrieval-Augmented Generation (RAG)
- Information Retrieval
- Semantic Search
- Vector Databases
- LLM Evaluation
- Prompt Engineering
- FastAPI
- React
- Docker
- Production-Style AI System Design
- Retrieval Optimization

---

# 🔮 Future Improvements

- Cross-encoder reranking
- Cloud vector databases
- CI/CD pipelines
- Production deployment
- Agentic workflows
- Financial visualizations
- Real-time SEC filing ingestion

---

# 👤 Author

**Pavan Teja Reddy Kallam**
