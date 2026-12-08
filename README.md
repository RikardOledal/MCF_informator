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


## Documentation

For detailed instructions and technical deep dives, see the `documentation/` folder:

- **[Setup & Installation](documentation/setup.md)** — Prerequisites, environment variables (`.env`), running locally with `uv` or Docker Compose.
- **[Architecture & Data Flow](documentation/architecture.md)** — End-to-end system flow: Firecrawl scraping, chunking, LanceDB ingestion, RAG agent, and API contract.


## Tech Stack

<img align="left" src="documentation/img/system_architecture.png" alt="bPrepared Bot" width="250" hspace="16"/>


| Layer | Technologies |
| :--- | :--- |
| **Package Management** | `uv` (workspaces), Python 3.13 |
| **AI & Retrieval** | Pydantic AI, LanceDB, Cohere Embeddings, Firecrawl |
| **Backend & Frontend** | FastAPI, Uvicorn, Streamlit |
| **Observability & Evals** | Pydantic Logfire, `pydantic-evals` |
| **DevOps & Cloud** | Docker, Docker Compose, GitHub Actions, Terraform, Azure | 

<br>

## Preview of Chatt Bot 

<img src="documentation/img/bprepared_chatt.png" width="700" alt="System Architecture">

Screenshot of the chatt bot in the application.