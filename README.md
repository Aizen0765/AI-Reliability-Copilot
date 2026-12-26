# AI Reliability Copilot

### An AI Helpdesk Agent Evaluation System

> A full-stack evaluation pipeline that compares two versions of an AI support agent, detects regressions in tool usage and task completion, and returns a grounded **pass / warn / fail** deployment verdict.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![React](https://img.shields.io/badge/React-Vite-61DAFB)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent-orange)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Trace%20Store-blue)
![pytest](https://img.shields.io/badge/Tests-25%20pytest%20tests-brightgreen)

---

## Overview

AI agents are not ordinary software. Their behaviour depends on prompts, models, tools, and retrieved context. A small prompt change can silently make an agent skip a tool call, answer from memory, or produce a less accurate response.

**AI Reliability Copilot** turns manual trace comparison into an automated deployment gate. It captures execution traces from a LangGraph customer-support agent, compares two agent versions, matches the differences against named regression patterns, and explains the result using retrieved evidence.

Built as the **TraceMind** capstone project for the **Summer Internship Program 2026** at **IGDTUW** in association with **Sansoftech Services Pvt. Ltd.**

---

## Problem

Engineering teams often decide whether a new agent version is safe by reading traces by hand. This is slow, inconsistent, and easy to get wrong.

Existing observability tools record traces and metrics, but they do not automatically:

- parse two traces into a common schema,
- diff tool-call sequences and arguments,
- match differences against regression patterns,
- produce a deployment verdict,
- explain the regression with grounded evidence.

AI Reliability Copilot addresses this gap.

---

## Key Features

- **LangGraph customer-support agent** with `lookup_order` and `search_policy` tools
- **RAG knowledge base** over FAQ, return, refund, shipping, and product-catalogue documents
- **Trace capture** via FastAPI and PostgreSQL JSONB storage
- **Evaluation Engine** with:
  - trace parser and comparator,
  - tool-call sequence and argument diffing,
  - 7 regression patterns,
  - hard-gate + weighted-scoring classifier,
  - `pass / warn / fail` verdict,
  - report builder
- **Grounded explanations** using a second ChromaDB collection of regression-pattern documents
- **React dashboard** with trace history, side-by-side comparison, verdicts, latency, and cost views
- **Automated test suite** with 25 pytest tests
- **Validated on a labelled dataset** of 20 execution traces: 10 Version A and 10 Version B

> The LLM does **not** decide the verdict. It only explains a verdict that has already been computed.

---

## Architecture

```mermaid
flowchart LR
    U[User / Engineer] --> A[LangGraph Support Agent]
    A --> T1[lookup_order]
    A --> T2[search_policy]
    T2 --> RAG[ChromaDB Policy Docs]
    A -->|POST /api/traces| B[FastAPI Backend]
    B --> DB[(PostgreSQL Traces + Reports)]
    B --> E[Evaluation Engine]
    E --> P[Trace Parser]
    P --> M[Regression Pattern Matcher]
    M --> C[Classifier: hard gates + weighted scoring]
    C --> R[Report Builder]
    R --> RP[ChromaDB Regression Patterns]
    R --> D[React Dashboard]
    D --> U
```

### High-level flow

1. The support agent answers a query and emits a trace.
2. The trace is posted to the FastAPI backend and stored in PostgreSQL.
3. The Evaluation Engine compares two traces.
4. Differences are matched against regression patterns.
5. A two-tier classifier produces a `pass / warn / fail` verdict.
6. A grounded explanation is generated from retrieved evidence.
7. The dashboard presents the comparison and recommendation to the engineer.

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Llama-3.1-8B-Instant via Groq API |
| Agent framework | LangChain + LangGraph `StateGraph` |
| Embeddings | `BAAI/bge-small-en-v1.5` via `sentence-transformers` |
| Vector store | ChromaDB |
| Backend | FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL with JSONB |
| Tracing | LangSmith + custom `POST /api/traces` logging |
| Frontend | React, Vite, Tailwind CSS, Recharts, Axios |
| Testing | pytest |
| Runtime | Python 3.12.4, Node.js |
| Dev tools | VS Code, Git/GitHub, GitHub Codespaces |

No GPU is required. The LLM runs remotely through Groq, and the embedding model is small.

---

## Repository Structure

```text
ai-reliability-copilot/
├── agent/                 # LangGraph customer-support agent
├── backend/               # FastAPI backend and PostgreSQL persistence
├── evaluation-engine/     # Trace parser, matcher, classifier, report builder
├── rag/                   # Document loader, chunking, embeddings, ChromaDB
├── frontend/              # React dashboard
├── tests/                 # pytest test suite
├── .env.example
├── requirements.txt
└── README.md
```

> Folder names may vary slightly by branch. Adjust commands if your module layout differs.

---

## Quick Start

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd ai-reliability-copilot
```

### 2. Create and activate a Python environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Add the required values to `.env`:

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Groq API key for Llama-3.1-8B-Instant |
| `LANGSMITH_API_KEY` | LangSmith tracing key |
| `DATABASE_URL` | PostgreSQL connection string |

### 5. Start the backend

```bash
uvicorn backend.main:app --reload
```

### 6. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

### 7. Run the support agent

```bash
python -m agent.main
```

Type a query such as:

```text
tell me status for ORD1003
```

or:

```text
What is shipping policy?
```

Traces are logged to the backend through `POST /api/traces`.

---

## Testing

Run the automated test suite:

```bash
pytest
```

The Evaluation Engine is covered by **25 pytest tests**, including parser, diff, pattern-matching, classifier, and report-builder behaviour.

---

## Evaluation Engine

The Evaluation Engine is the core of the project.

### Inputs

- Trace A: baseline agent version
- Trace B: candidate agent version

### Processing

1. **Parse** both traces into a common schema.
2. **Diff** tool-call sequences, tool arguments, task-completion flags, latency, and cost.
3. **Match** differences against 7 regression patterns.
4. **Classify** with:
   - hard gates for critical failures,
   - weighted scoring for softer signals.
5. **Build** a JSON report.
6. **Explain** the regression using retrieved debugging-pattern evidence.

### Output

A structured report containing:

- verdict: `pass`, `warn`, or `fail`,
- detected regression patterns,
- evidence from the trace diff,
- grounded explanation,
- latency and cost comparison.

---

## Data Contracts

The team agreed on JSON schemas for traces and reports and enforced them with Pydantic models.

A trace includes:

- run ID,
- agent version,
- steps,
- tool calls,
- task-completed flag,
- total latency,
- cost metadata.

A report includes:

- compared trace IDs,
- verdict,
- matched regression patterns,
- evidence,
- grounded explanation.

---

## Dashboard

The React dashboard provides:

- trace history,
- side-by-side trace comparison,
- verdict and regression summary,
- grounded explanation,
- latency and cost views.

It is designed for the engineer who makes the final deployment decision.

---

## Scope

### In scope

- Comparing two traces of a LangChain/LangGraph support agent
- Latency, cost, and task-completion comparison
- RAG-based, evidence-backed explanations
- PostgreSQL trace storage
- React dashboard

### Out of scope

- Automatic bug fixing
- Self-correcting agents
- Prompt optimisation
- Multi-tenant support and authentication
- Evaluating arbitrary third-party agent architectures

---

## Results

- End-to-end system ingests live traces and produces evaluation reports.
- Evaluation Engine validated on **20 labelled traces**: 10 Version A and 10 Version B.
- **25 pytest tests** passing in the evaluation module.
- Average agent cost reported by the dashboard: approximately **$0.0044 per run**.

---

## Limitations

- The system is a research and internship capstone prototype, not production-hardened.
- It targets a specific LangChain/LangGraph support-agent architecture.
- Authentication and multi-tenancy are not implemented.
- The explanation module is grounded in retrieved evidence, but human review is still recommended before deployment.

---

## Team

**Team TraceMind *

| Member | Contribution |
|---|---|
| Ekta Yadav | Evaluation Engine: trace parser, regression pattern matcher, classifier, report builder, test suite, final documentation |
| Vikhyaat Sharma | Independent module contribution |
| Vaishnavi Shukla | Independent module contribution |
| Raksha Dagar | Independent module contribution |
| Aditi Dua | Independent module contribution |



## License

This project is licensed under the **MIT License**.

Copyright (c) 2026 Vikhyaat Sharma

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

See the [LICENSE](LICENSE) file for the full text.
