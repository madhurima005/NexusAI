# NexusAI

### Multi-Tenant Agentic RAG & Research Platform

NexusAI is a full-stack AI research platform that enables users to create isolated workspaces, ingest documents, and perform document-grounded research through a multi-agent architecture.

Unlike conventional RAG chatbots, NexusAI combines advanced retrieval strategies, specialized AI agents, persistent conversation state, asynchronous document ingestion, and quantitative retrieval evaluation within a cloud-deployed application.

**Live Demo:** [NexusAI](https://nexus-ai-smoky-two.vercel.app)

---

## Key Features

- Multi-tenant workspace architecture with user-level data isolation.
- JWT-based authentication and secure password hashing.
- Background PDF ingestion and document processing.
- Five configurable retrieval strategies.
- Supervisor-based multi-agent orchestration.
- Evidence-grounded responses with source citations.
- Persistent conversation history and agent checkpoints.
- Real-time agent execution updates through Server-Sent Events.
- Content-hash-based document deduplication.
- Persistent cloud document and vector index storage.
- Quantitative retrieval evaluation framework.
- Docker-based backend deployment.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Redux Toolkit, Tailwind CSS, Vite |
| Backend | Python, FastAPI, Pydantic |
| Agent Orchestration | LangGraph, LangChain |
| LLM and Embeddings | Google Gemini |
| Vector Search | FAISS |
| Sparse Retrieval | BM25 |
| Reranking | Cross-Encoder |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Agent Persistence | LangGraph PostgreSQL Checkpointer |
| Object Storage | Supabase S3-compatible Storage |
| Authentication | JWT, Argon2 |
| Deployment | Docker, Render, Vercel, Supabase |

## System Architecture

```mermaid
flowchart TD
    U[User] --> F[React Frontend - Vercel]
    F -->|REST API and SSE| B[FastAPI Backend - Render]

    B --> AUTH[Authentication and Authorization]
    AUTH --> WS[Workspace Services]

    WS --> DS[Document Service]
    WS --> CS[Conversation Service]

    DS --> IP[Background Ingestion Pipeline]
    IP --> PDF[PDF Parsing and Chunking]
    PDF --> EMB[Gemini Embeddings]
    EMB --> VS[FAISS Vector Store]

    CS --> AG[LangGraph Multi-Agent System]
    AG --> RS[Retrieval Service]
    RS --> VS
    RS --> DB[(PostgreSQL)]

    AG --> LLM[Gemini LLM]
    AG --> CP[PostgreSQL Checkpoints]

    DS --> S3[(Object Storage)]
    VS --> S3
    WS --> DB
```

## Multi-Agent Architecture

NexusAI uses a supervisor-based orchestration pattern to coordinate specialized agents.

