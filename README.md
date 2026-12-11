# Agentic Financial Reconciliation & Operations Automation

An AI-powered financial operations system for invoice-to-payment reconciliation, discrepancy investigation, and payment tracking.

Built with **Python, LangGraph, LangChain, MCP, and PostgreSQL**, the system coordinates specialized AI agents to interact with structured financial data, retrieve operational policies, and execute multi-step reconciliation workflows.

The architecture combines LLM-driven orchestration with deterministic SQL-based validation to support reliable, traceable financial operations.

## Overview

Financial reconciliation requires matching invoices, payments, and ledger entries across financial systems. Identifying discrepancies often involves manual investigation, business rule validation, and consultation of operational policies.

This project explores how agentic AI can streamline these workflows through specialized agents, structured database tools, and retrieval-augmented generation.

### Key Features

- **Autonomous Reconciliation:** Match invoices against payments, identify discrepancies, and generate resolution recommendations.
- **Invoice Investigation:** Retrieve invoice statuses, inspect line items, and analyze outstanding balances and aging information.
- **Payment Tracking:** Investigate payment batches, settlement statuses, and unmatched ledger entries.
- **Policy-Aware Reasoning:** Retrieve reconciliation policies, tolerance thresholds, and payment procedures using RAG.
- **Tool Integration:** Connect agents to structured financial data through SQL tools and MCP.
- **Execution Observability:** Persist structured workflow metadata and execution traces in PostgreSQL.
- **Domain Adaptation:** Explore parameter-efficient fine-tuning using PEFT and LoRA.

---

## Architecture

The system uses **LangGraph** to orchestrate specialized agents across financial operations workflows.

```mermaid
flowchart TD
    A[User Request] --> B[LangGraph Orchestrator]

    B --> C[Reconciliation Agent]
    B --> D[Invoice Agent]
    B --> E[Payment Agent]

    C --> F[SQL Tools]
    D --> F
    E --> F

    C --> G[RAG Pipeline]
    D --> G
    E --> G

    F --> H[(PostgreSQL)]
    G --> I[Financial Policies]

    C --> J[Structured Results]
    D --> J
    E --> J

    J --> K[Execution Metadata & Audit Trail]

    L[PEFT / LoRA Adaptation] -.-> B
```

### Architectural Components

| Component | Responsibility |
|---|---|
| LangGraph Orchestrator | Coordinates agent execution and workflow transitions |
| Specialized Agents | Handle reconciliation, invoice investigation, and payment tracking |
| LangChain | Provides LLM and tool integration abstractions |
| MCP | Standardizes external tool integration |
| SQL Tools | Retrieve and query structured financial records |
| RAG Pipeline | Retrieves relevant financial policies and procedures |
| PostgreSQL | Stores invoices, payments, ledger entries, and execution metadata |
| PEFT / LoRA | Supports optional domain-specific model adaptation |

### Design Principles

**Deterministic Financial Validation**

Financial matching and validation rely on structured records and explicit business rules rather than exclusively on LLM-generated conclusions.

**Tool-Driven Execution**

Agents interact with financial data through defined tools and structured interfaces.

**Policy-Grounded Reasoning**

Relevant financial procedures and reconciliation policies provide contextual grounding for agent responses.

**Traceable Workflows**

Execution metadata and structured traces support workflow inspection, debugging, and auditing.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| Agent Patterns | ReAct, Tool Calling |
| Tool Integration | Model Context Protocol (MCP) |
| Retrieval | RAG, Vector Search |
| Model Adaptation | Hugging Face PEFT, LoRA |
| Database | PostgreSQL, SQL |
| Infrastructure | Docker, Docker Compose |
| CI/CD | GitHub Actions |

---

## Core Workflows

### 1. Invoice-to-Payment Reconciliation

The primary workflow investigates relationships between invoices, payments, and ledger entries.

Capabilities:

- Retrieve relevant financial records.
- Match invoices against payment records.
- Identify missing, unmatched, or inconsistent entries.
- Apply reconciliation tolerances and business rules.
- Retrieve relevant policies for discrepancy investigation.
- Generate structured findings and resolution recommendations.

### 2. Invoice Investigation

Provides natural-language and CLI-based access to invoice information.

Capabilities:

- Invoice status lookup.
- Line-item inspection.
- Outstanding balance analysis.
- Invoice aging queries.

### 3. Payment Investigation

Provides visibility into payment processing and settlement records.

Capabilities:

- Payment batch lookup.
- Settlement status inspection.
- Unmatched payment investigation.
- Ledger entry tracing.

### 4. Policy Retrieval (RAG)

Retrieves contextual information from financial policy documents and operational playbooks.

Example knowledge areas:

- Reconciliation tolerance thresholds.
- Payment processing procedures.
- Exception handling guidelines.
- Escalation policies.

Retrieved context supports more consistent, policy-aware agent responses.

### 5. Domain-Specific Model Adaptation

An optional fine-tuning pathway using Parameter-Efficient Fine-Tuning (PEFT) and Low-Rank Adaptation (LoRA).

The objective is to explore adapting language models to financial terminology, domain-specific instructions, and structured operational tasks without requiring full model fine-tuning.

---

## Getting Started

### Prerequisites

- Python 3.10+
- Docker and Docker Compose
- API key from a supported LLM provider for live agent execution

### 1. Clone the Repository

```bash
git clone https://github.com/emna-khemiri/Agentic-Financial-Reconciliation-Operations-Automation.git
cd Agentic Financial-Reconciliation-Operations-Automation
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Configure the required database and LLM provider settings in `.env`.

Set `OPENAI_API_KEY` or the corresponding supported provider credentials to enable live LLM execution.

### 3. Start PostgreSQL

```bash
docker compose up -d postgres
```

### 4. Install the Python Package

```bash
cd python

python -m venv .venv

source .venv/bin/activate

pip install -e .
```

### 5. Explore the CLI

Display available commands:

```bash
python -m reconciliation_agent.cli --help
```

Run a reconciliation workflow:

```bash
python -m reconciliation_agent.cli reconcile --invoice INV-1001
```

### Local Execution

The CLI supports a deterministic SQL-backed fallback for local demonstrations when an LLM API key is unavailable.

This allows basic reconciliation functionality to be explored without live LLM execution.

---

## Repository Structure

```text
.
├── python/
│   └── reconciliation_agent/
│       ├── agents/
│       ├── orchestration/
│       ├── tools/
│       ├── rag/
│       ├── lora/
│       └── cli.py
│
├── infra/
│   └── postgres/
│       ├── schema/
│       ├── seed/
│       └── observability/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Testing & CI/CD

GitHub Actions automates validation of the Python package and core execution path.

The CI pipeline currently covers:

- Python package installation.
- Import validation.
- Smoke testing of reconciliation against seeded financial records.

---

## Engineering Considerations

The architecture addresses several important challenges in financial AI applications.

| Challenge | Approach |
|---|---|
| Financial accuracy | Structured SQL data and deterministic validation |
| Unreliable LLM outputs | Constrained tool interactions and structured results |
| Policy consistency | Retrieval-augmented contextual grounding |
| Traceability | Persisted workflow execution metadata |
| Extensibility | Modular agents and graph-based orchestration |
| Reproducibility | Docker-based infrastructure and seeded data |

---

## Future Development

Potential extensions include:

- **Human-in-the-Loop Approvals:** Introduce approval gates before sensitive financial operations.
- **Idempotent Execution:** Prevent duplicate processing and support safe workflow retries.
- **Advanced Evaluation:** Measure reconciliation accuracy, tool-call reliability, retrieval quality, and task completion rates.
- **Production Observability:** Add distributed tracing, latency monitoring, and structured failure analysis.
- **Model Adaptation:** Implement and evaluate LoRA fine-tuning against financial-domain benchmarks.
- **External Integrations:** Connect accounting systems, payment providers, and additional financial data sources.

---

## Project Information

| Attribute | Details |
|---|---|
| Domain | FinTech / Financial Operations |
| Focus | Agentic AI, Financial Reconciliation, Workflow Automation |
| Language | Python |
| Architecture | Multi-Agent, Graph-Based Orchestration |
| Database | PostgreSQL |
| Status | Development |

**Core Technologies:** Python · LangGraph · LangChain · MCP · RAG · PostgreSQL · PEFT/LoRA
