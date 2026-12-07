# Architecture & Data Flow

This document describes the system architecture, data ingestion pipeline, agentic RAG flow, observability setup, and cloud deployment model for **bPrepared (MCF Informator)**.

## Table of Contents

* [1. Project Structure](#1-project-structure)
* [2. System Overview](#2-system-overview)
* [3. Data & Ingestion Pipeline](#3-data--ingestion-pipeline)
* [4. Backend & Agent Flow](#4-backend--agent-flow)
* [5. Frontend](#5-frontend)
* [6. Observability & Evaluations](#6-observability--evaluations)
* [7. DevOps & Cloud Infrastructure](#7-devops--cloud-infrastructure)

## 1. Project Structure

```text
MCF_informator/
├── backend/          # FastAPI server, Pydantic AI agent, tools, ingestion & LanceDB
├── frontend/         # Streamlit chat application and UI assets
├── data/             # Scraped & cleaned MCF Markdown articles
├── documentation/    # Detailed project documentation (setup, architecture, ops)
├── dockerfiles/      # Dockerfiles for backend and frontend services
├── infra/            # Terraform IaC configuration for Azure deployment
├── tests/            # Automated evaluation suite (pydantic-evals)
└── .github/          # CI/CD workflows
```

## 2. System Overview

![bPrepared System Architecture](img/system_architecture.png)

**bPrepared** is structured as a decoupled full-stack AI application split into three main layers:

1. **Backend & Frontend:** A Streamlit chat interface communicates over HTTP with a FastAPI backend running a Pydantic AI agent. The agent combines semantic search in a local **LanceDB** vector database with live lookups against external APIs (**MCF API** and **Nominatim API**).
2. **Observability & Evals:** All API requests, LLM calls, and tool executions are traced in **Pydantic Logfire**, while **pydantic-evals** continuously scores response quality, language adherence, and prompt-injection resilience.
3. **DevOps & Cloud:** **GitHub Actions** automates linting, evaluations, and container builds via **Docker**, deploying the services to **Azure** infrastructure provisioned with **Terraform**.

## 3. Data & Ingestion Pipeline

To ground the assistant in official Swedish crisis preparedness guidance without requiring live web scraping at runtime, the knowledge base is built in two offline stages:

### Stage 1: Scraping & Cleaning (`backend/src/backend/scrape_mcf.py`)
* Uses **Firecrawl** to map and batch-scrape articles under `https://www.mcf.se/sv/rad-till-privatpersoner/` (excluding anchor links and PDFs).
* Cleans the extracted Markdown by stripping soft hyphens (`\u00ad`), social sharing footers, and cookie banners.
* Prepends YAML frontmatter (`title` and `url`) to each article and saves the cleaned files to `data/mcf_markdown/` so source citations can be surfaced to users.

### Stage 2: Chunking & Vector Ingestion (`backend/src/backend/ingestion.py`)
* Parses each Markdown file to extract `title`, `url`, and body text.
* Splits long articles at paragraph boundaries (`max_chars=1200`) using `textwrap.wrap` to avoid mid-word splits and stay within the embedding model's token limit.
* Prepends the article title to each chunk for stronger semantic context.
* Generates 1024-dimensional embeddings via **Cohere (`embed-multilingual-v3.0`)** and stores them in the `mcf_articles` table in **LanceDB** (`backend/data/lancedb/mcf_articles.lance/`) using the `MCFArticle` schema (`backend/src/backend/data_models.py`).

## 4. Backend & Agent Flow

The backend is served by **FastAPI** and **Uvicorn** (`backend/src/backend/api.py`) and exposes the primary query endpoint (`POST /rag/query`).

When a user submits a question, the **Pydantic AI** agent (`backend/src/backend/rag.py`) orchestrates the response:

1. **Prompt & Instructions (`prompts.py`):** Loads system instructions (managed via Logfire variables with local fallbacks) that keep the assistant focused on Swedish civil defence, enforce answering in the user's language, and guard against prompt injection.
2. **Tool Selection (`tools.py`, `tools_functions.py`):** Depending on the user's intent, the agent dynamically invokes one or more tools:
   * **Knowledge Base Retrieval (LanceDB):** Performs semantic vector search against `mcf_articles` to retrieve relevant crisis preparedness guidance and source URLs.
   * **Shelter Lookup (Nominatim API + MCF API):** For location-based queries (e.g., finding the nearest shelter / *skyddsrum*), the agent geocodes the user's address via **OpenStreetMap Nominatim** and queries the **MCF API** to locate nearby shelters.
3. **Structured Response:** Returns the grounded answer along with source references back to FastAPI, which responds to the client as JSON.

## 5. Frontend

The user interface is built with **Streamlit** (`frontend/src/frontend/app.py`):

* Uses a two-column layout displaying the **bPrepared** bot avatar (`frontend/assets/bPrepared_bot.png`) alongside a scrollable chat interface.
* Maintains conversation history in `st.session_state`.
* Sends user prompts to `API_URL/rag/query` (defaulting to `http://localhost:8000` locally, or the Azure backend URL in production) and renders both the assistant's response and cited sources.

## 6. Observability & Evaluations

* **Pydantic Logfire (`backend/src/backend/observability.py`):** Instruments FastAPI, Pydantic AI agent runs, tool calls, latency, and LLM token usage. Also provides centralized prompt variable management.
* **Automated Evals (`tests/evals.py`):** Uses **pydantic-evals** to run test cases against the live `/rag/query` endpoint, evaluating responses with `LLMJudge` rubrics (factual grounding, language matching, out-of-scope refusal) alongside operational constraints (`MaxDuration`, `MaxModelRequests`).

## 7. DevOps & Cloud Infrastructure

* **Containerization (`dockerfiles/`, `docker-compose.yaml`):** Separate Dockerfiles for `backend` and `frontend` built from the `uv` workspace root. Docker Compose orchestrates both services for local end-to-end testing.
* **CI/CD (`.github/workflows/`):** GitHub Actions runs **Ruff** linting/formatting checks, executes automated evaluations, and builds/pushes container images.
* **Infrastructure as Code (`infra/`):** **Terraform** provisions the Azure environment, including the Resource Group, Azure Container Registry (ACR), and hosted Web Apps for both the API and frontend.