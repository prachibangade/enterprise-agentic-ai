# Enterprise Agentic AI Workflow Assistant

An internal assistant that answers policy questions (RAG), reads employee data and
raises IT tickets (MCP tools), with human approval before any write.
All data is fictional. Runs on free tools: Groq free tier and local models.

## Architecture

    Streamlit -> FastAPI -> LangGraph agent -> Groq LLM
                               |-- policy search -> ChromaDB (MiniLM embeddings)
                               |-- MCP client -> MCP server -> SQLite
    Graph: agent -> [approval] -> tools -> agent -> END

## Setup (Windows PowerShell, Python 3.11 or newer)

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env        # then paste your Groq key into .env
    python create_policies.py
    python -m rag.ingestion       # first run downloads the embedding model
    python -m database.seed
    pytest -v

## Run

Terminal 1:

    python -m uvicorn app.main:app

Terminal 2 (activate venv again):

    python -m streamlit run frontend/streamlit_app.py

## Evaluate

    python -m evaluation.evaluate
    python -m evaluation.evaluate --llm

## Design decisions

- The LLM never sees or sets `employee_id`; the server injects it.
- Tickets are created only after approval (LangGraph `interrupt`).
- Parameterized SQL; the LLM cannot run arbitrary queries.
- Tests use a fake LLM and a temporary database, so CI needs no API key.

## Limitations

- Demo tokens stand in for real authentication.
- Conversation memory is in RAM and is lost on restart.
- MCP runs locally over stdio.
- Evaluation covers retrieval hit rate, first-step tool choice and latency,
  not answer faithfulness.
