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
