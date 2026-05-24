# Optimized RAG Pipeline with Caching and BetterDB Observability

## Description

This project demonstrates a minimal **Retrieval-Augmented Generation (RAG)** pipeline with full observability using BetterDB. It highlights how AI applications using Redis for caching, session memory, and rate limiting can develop hidden issues such as missing TTLs or memory leaks — and how BetterDB helps monitor, debug, and resolve them.


## Features

* FastAPI backend for PDF ingestion and querying
* OpenAI for embeddings and LLM completions
* Redis (Upstash or local Valkey) for:

  * Caching
  * Session memory
  * Rate limiting
* BetterDB agent for persistent Redis observability
* Step-by-step guide for setup, testing, and monitoring

## Architecture
![System Architecture](./architecture.png)

## Tech Stack

| Component        | Technology                |
| ---------------- | ------------------------- |
| API              | FastAPI                   |
| LLM & Embeddings | OpenAI                    |
| Data Store       | Redis (Upstash or Valkey) |
| Observability    | BetterDB Cloud + Agent    |
| Containerization | Docker                    |


## Prerequisites

Ensure you have the following installed/configured:

* Python 3.12+
* `uv` package manager
* Docker
* GEMINI API Key
* Redis instance
* BetterDB account

## Setup Guide

### 1. Setup Environment

 Clone the Repository

```bash
git clone https://github.com/Jerry-britto/rag-observability-demo.git
cd rag-observability-demo
```

Create Virtual Environment

```bash
uv venv --python 3.12
source .venv/bin/activate
```
 Install Dependencies

```bash
uv pip install fastapi uvicorn pypdf numpy pydantic-settings python-multipart openai redis python-dotenv chromadb streamlit
```
 Configure Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Add the following values:

```env
GOOGLE_API_KEY=your_openai_api_key
REDIS_URL=redis://localhost:6379
BETTERDB_TOKEN=your_betterdb_token
```


### 2. Configure Redis (Local Valkey)

Start Valkey using Docker Compose:

```bash
docker-compose up -d
docker-compose ps
```

Wait until the container status becomes **healthy**.

Ensure your `.env` contains:

```env
REDIS_URL=redis://localhost:6379
```

---

### 3. Connect BetterDB Agent

Connect the BetterDB Agent container to Local Valkey:

```bash
docker run -d \
  --name betterdb-agent-local \
  -e VALKEY_HOST=host.docker.internal \
  -e VALKEY_PORT=6379 \
  -e BETTERDB_CLOUD_URL=wss://betterdb-test1.app.betterdb.com/agent/ws \
  -e BETTERDB_TOKEN=<your_betterdb_agent_token> \
  betterdb/agent:1.4.0
```

> **Linux Users:**
> Replace `host.docker.internal` with `172.17.0.1`.

### 4. Start Application

Run the FastAPI server:

```bash
uvicorn rag.main:app --reload --port 8000
```


### 5. Test the RAG Pipeline

#### Ingest a PDF

```bash
curl -F "file=@your_file.pdf" \
     -H "X-User-ID: demo" \
     http://localhost:8000/ingest
```


#### Query the Pipeline

```bash
curl -X POST http://localhost:8000/query \
     -H "Content-Type: application/json" \
     -H "X-User-ID: demo" \
     -d '{
       "query": "What is BetterDB?",
       "session_id": "default"
     }'
```

### 6. Interact with BetterDB using it's MCP server
Integrate the following MCP server configuration to your MCP Client (Claude, Cursor, Antigravity, VSCode, etc.)
```json
{
  "servers": {
    "betterdb": {
      "type": "stdio",
      "command": "npx",
      "args": ["@betterdb/mcp"],
      "env": {
        "BETTERDB_URL": <YOUR_BETTERDB_URL>,
        "BETTERDB_TOKEN": <YOUR_BETTERDB_TOKEN>
      }
    }
  }
}
```
You can now ask some questions regarding your overall caching performance. Some examples are as follows:
```
"What are the slowest commands in the last 24h?"
"Show me memory breakdown by namespace"
"Who are the top clients by command count?"
"Show me any anomalies detected"
"Show the complete incident timeline"
```

---

## Streamlit Interface (No-Code UI)

You can use a simple Streamlit web interface to interact with the RAG pipeline without writing any code or using curl commands.

### 1. Install Streamlit (if not already installed)

```
pip install streamlit
```

### 2. Run the Streamlit App

```
streamlit run streamlit_app.py
```

### 3. Usage
- **Ingest PDFs:** Upload a PDF from the sidebar to ingest it into the RAG system.
- **Ask Questions:** Enter your question and session/user info in the main panel and get answers instantly.
- **Stats & Health:** Use the sidebar buttons to check backend stats and health.

The Streamlit app will connect to your FastAPI backend (default: `http://localhost:8000`).

> You can change the backend URL by setting the `RAG_BACKEND_URL` environment variable before running Streamlit:
> 
> ```bash
> export RAG_BACKEND_URL=http://your-backend-host:8000
> streamlit run streamlit_app.py
> ```

