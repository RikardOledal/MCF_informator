# bPrepared — MCF Informator

**bPrepared** is an AI-powered assistant designed to answer questions about Swedish civil defence and crisis preparedness. Built as a Retrieval-Augmented Generation (RAG) application, it takes its answers from official guidance provided by **Myndigheten för civil beredskap (MCF)**, helping citizens quickly find reliable information on topics such as home preparedness, shelters, fire safety, and emergency warnings (VMA).

---

## Key Features

- **RAG-Powered Q&A:** Retrieves relevant context from over 100 official MCF articles stored in a **LanceDB** vector database using **Cohere** multilingual embeddings.
- **Agentic Backend:** Powered by **FastAPI** and **Pydantic AI** with tool-calling capabilities and centralized prompt management.
- **Interactive Chat UI:** A clean, two-column **Streamlit** interface featuring the *bPrepared* assistant.
- **Observability & Evals:** End-to-end tracing with **Pydantic Logfire** and automated LLM evaluations via **pydantic-evals**.
- **Cloud-Ready:** Containerized with **Docker** and provisioned on **Azure** using **Terraform** and **GitHub Actions**.

---

## Project Structure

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

---

## Documentation

For detailed instructions and technical deep dives, see the `documentation/` folder:

- **[Setup & Installation](documentation/setup.md)** — Prerequisites, environment variables (`.env`), running locally with `uv` or Docker Compose.
- **[Architecture & Data Flow](documentation/architecture.md)** — End-to-end system flow: Firecrawl scraping, chunking, LanceDB ingestion, RAG agent, and API contract.
- **[Evaluation & Observability](documentation/evals_and_observability.md)** — How `pydantic-evals`, `LLMJudge`, and Logfire are configured and run.
- **[Deployment & Infrastructure](documentation/deployment.md)** — CI/CD pipelines, Docker builds, and Terraform setup for Azure.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Package Management** | `uv` (workspaces), Python 3.13 |
| **AI & Retrieval** | Pydantic AI, LanceDB, Cohere Embeddings, Firecrawl |
| **Backend & Frontend** | FastAPI, Uvicorn, Streamlit |
| **Observability & Evals** | Pydantic Logfire, `pydantic-evals` |
| **DevOps & Cloud** | Docker, Docker Compose, GitHub Actions, Terraform, Azure |