# Setup & Installation

This guide walks you through setting up **bPrepared (MCF Informator)** locally for development or running it via Docker Compose.

## Table of Contents

* [Quick Command Overview](#quick-command-overview)
* [Prerequisites](#prerequisites)
* [1. Clone the Repository](#1-clone-the-repository)
* [2. Configure Environment Variables](#2-configure-environment-variables)
* [3. Running Locally with `uv`](#3-running-locally-with-uv)
* [4. Running with Docker Compose](#4-running-with-docker-compose)
* [5. Data & Vector Database (Optional)](#5-data--vector-database-optional)
* [6. Code Quality & Evaluations](#6-code-quality--evaluations)

---

## Quick Command Overview

All commands below are run from the **project root** (`MCF_informator/`):

| Task | Command |
| :--- | :--- |
| **Install / sync all packages** | `uv sync --all-packages` |
| **Run Backend API (FastAPI)** | `uv run uvicorn backend.api:app --reload` |
| **Run Frontend (Streamlit)** | `uv run streamlit run frontend/src/frontend/app.py` |
| **Run Both via Docker Compose** | `docker compose up --build` |
| **Run LLM Evaluations** | `uv run tests/evals.py` *(requires backend running)* |
| **Rebuild Vector DB (LanceDB)** | `uv run python -m backend.ingestion` |
| **Re-scrape MCF Articles** | `uv run python -m backend.scrape_mcf` |
| **Run Linter & Formatter (Ruff)** | `uv run ruff check . && uv run ruff format --check .` |

---

## Prerequisites

* **Python 3.13+**
* **[uv](https://docs.astral.sh/uv/)** (Python package and workspace manager)
* **Docker & Docker Compose** *(optional, for containerized execution)*
* **API Keys:**
  * **NVIDIA API** (LLM inference)
  * **Cohere API** (multilingual embeddings for LanceDB search & ingestion)
  * **Pydantic Logfire** *(optional, for tracing and managed prompts)*
  * **Firecrawl API** *(optional, only required if re-scraping MCF articles)*

---

## 1. Clone the Repository

```bash
git clone https://github.com/RikardOledal/MCF_informator
cd MCF_informator
```

---

## 2. Configure Environment Variables

Copy `example.env` to `.env` in the project root and add your personal API keys:

```bash
cp example.env .env
```

Example `.env`:

```env
NVIDIA_API ="your-nvidia-api-key" 
FIRECRAWL_API_KEY ="your-firecrawl-api-key" 
COHERE_API_KEY ="your-cohere-api-key" 

LOGFIRE_TOKEN ="your-logfire-token"
LOGFIRE_PROMPTS="your-logfire-prompts-api-key"

API_URL="your-backend-url" # Optional: Override backend URL for the Streamlit frontend (default: http://localhost:8000)
```

## 3. Running Locally with `uv`

This repository is structured as a **uv workspace** containing both `backend` and `frontend` packages.

### Install Dependencies

From the project root, sync all workspace packages:

```bash
uv sync --all-packages
```

**Tip:** Always use `--all-packages` when syncing from the root so `uv` keeps dependencies for both `backend`, `frontend`, and root dev tools in the shared `.venv`.

### Start the Backend (FastAPI)

In your first terminal (from the project root):

```bash
uv run uvicorn backend.api:app --reload
```

The API will be available at `http://localhost:8000` (interactive docs at `http://localhost:8000/docs`).

### Start the Frontend (Streamlit)

In a second terminal (from the project root):

```bash
uv run streamlit run frontend/src/frontend/app.py
```

The chat interface will open at `http://localhost:8501`.

---

## 4. Running with Docker Compose

To run both the backend and frontend in containers:

```bash
docker compose up --build
```

* **Frontend:** `http://localhost:8501`
* **Backend API:** `http://localhost:8000`

Stop the services with `Ctrl+C` or:

```bash
docker compose down
```

---

## 5. Data & Vector Database (Optional)

The scraped MCF Markdown files (`data/mcf_markdown/`) and the pre-built LanceDB vector database (`backend/data/lancedb/mcf_articles.lance/`) are already included in the repository so you can run the application immediately.

If you want to rebuild the database or refresh the source articles:

### Rebuild the LanceDB Vector Database

Re-chunks all `.md` files in `data/mcf_markdown/` and generates fresh embeddings using Cohere (`embed-multilingual-v3.0`):

```bash
uv run python -m backend.ingestion
```

*(Note: Takes ~2 minutes due to built-in rate-limit pacing for Cohere's trial tier.)*

### Re-scrape MCF Articles

Costs is 1 credit per article so the total cost for scraping all 100+ articles is ~100 credits. You can check your Firecrawl credit balance at [https://firecrawl.com/account](https://firecrawl.com/account).

Requires `FIRECRAWL_API_KEY` in `.env`:

```bash
uv run python -m backend.scrape_mcf
```

---

## 6. Code Quality & Evaluations

### Linting & Formatting (Ruff)

```bash
uv run ruff check .
uv run ruff format --check .
```

To install pre-commit hooks locally:

```bash
uv run pre-commit install
```

### Run LLM Evaluations

Make sure the FastAPI backend is running on `http://127.0.0.1:8000`, then run:

```bash
uv run tests/evals.py
```