# bPrepared — MCF Informator

<img align="left" src="documentation/img/bPrepared_bot.png" alt="bPrepared Bot" width="150" hspace="16"/>

**bPrepared** is an AI-powered assistant designed to answer <br>
questions about Swedish civil defence and crisis preparedness.<br>
Built as a Retrieval-Augmented Generation (RAG) application,<br>
it takes its answers from official guidance provided by Myndigheten<br>
för civil beredskap (MCF), helping citizens quickly find reliable<br>
information on topics such as home preparedness, shelters, fire safety,<br>
and emergency warnings (VMA).<br>

<br clear="left"/>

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

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Package Management** | `uv` (workspaces), Python 3.13 |
| **AI & Retrieval** | Pydantic AI, LanceDB, Cohere Embeddings, Firecrawl |
| **Backend & Frontend** | FastAPI, Uvicorn, Streamlit |
| **Observability & Evals** | Pydantic Logfire, `pydantic-evals` |
| **DevOps & Cloud** | Docker, Docker Compose, GitHub Actions, Terraform, Azure |