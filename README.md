# AI Memory System

A FastAPI-based memory layer for conversational AI that combines short-term, long-term, and episodic memory with embedding-based retrieval. The project is designed to demonstrate how an LLM app can remember user context across sessions using MongoDB, Redis, and Ollama.

## Overview

This repository contains:

- A Python FastAPI application for AI memory and chat orchestration
- MongoDB-backed persistence for messages, summaries, and episodic memory
- Redis-backed short-term memory cache
- Ollama integration for local LLM inference and embeddings
- A lightweight static chat/demo interface served by the backend
- Sample Node.js demo files that are separate from the core AI memory system

## Key Features

- Short-term memory retrieval from recent conversation history
- Long-term summary generation for sessions and users
- Episodic memory extraction from user statements
- Embedding-based retrieval of relevant facts using cosine similarity
- FastAPI endpoints for chat and memory introspection
- Local model support via Ollama
- MongoDB + Redis storage for persistence and fast memory access

## Architecture

The core application lives in `AI_Memory/`.

- `AI_Memory/server/main.py` — FastAPI app startup and router registration
- `AI_Memory/server/models.py` — Pydantic request/response models
- `AI_Memory/server/routers/chat.py` — chat endpoint for memory-aware replies
- `AI_Memory/server/routers/introspect.py` — memory inspection endpoints
- `AI_Memory/server/services/memory_logic.py` — orchestration for memory composition, summarization, and reply generation
- `AI_Memory/server/services/embeddings.py` — embedding generation and retrieval logic
- `AI_Memory/server/services/ollama_client.py` — local Ollama integration
- `AI_Memory/server/services/redis_cache.py` — Redis short-term memory cache
- `AI_Memory/server/dbimpl/mongo.py` — MongoDB persistence layer
- `AI_Memory/static/` — frontend/static demo assets
- `AI_Memory/run_server.py` — local server runner

## Tech Stack

- Python 3.10+
- FastAPI
- MongoDB
- Redis
- Ollama
- Pydantic
- NumPy
- PyMongo / Motor

## Prerequisites

Before running the project, make sure you have:

- Python 3.10 or later installed
- MongoDB running locally or remotely
- Redis installed and running
- Ollama installed and running locally
- An Ollama model available, such as `llama3.1:8b`

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Lakshmibharathy11/AI-Memory-System---FastAPI-MongoDB-Ollama-LLM.git
cd AI-Memory-System---FastAPI-MongoDB-Ollama-LLM
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install Python dependencies:

```bash
cd AI_Memory
pip install -r requirements.txt
```

4. Pull an Ollama model:

```bash
ollama pull llama3.1:8b
```

5. Set up environment variables:

Create a `.env` file inside the `AI_Memory` directory if needed:

```env
MONGODB_URI=mongodb://localhost:27017/
REDIS_URL=redis://localhost:6379/0
CHAT_MODEL=llama3.1:8b
EMBED_MODEL=llama3.1:8b
```

## Running the Application

Start the FastAPI server:

```bash
cd AI_Memory
python run_server.py
```

This runs the app with Uvicorn on:

- http://localhost:8000
- Swagger docs: http://localhost:8000/docs

You can also run it manually:

```bash
cd AI_Memory
uvicorn server.main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Health and Root

- `GET /` — service metadata and available routes
- `GET /health` — health check

### Chat

- `POST /api/chat`

Request body:

```json
{
  "user_id": "user-123",
  "session_id": "session-abc",
  "message": "Remember that I prefer concise explanations."
}
```

Example:

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-123",
    "session_id": "session-abc",
    "message": "My favorite language is Python."
  }'
```

### Memory Introspection

- `GET /api/memory/{user_id}`
- `GET /api/aggregate/{user_id}`

These endpoints expose:

- recent short-term memory
- long-term user/session summaries
- episodic memory facts
- aggregated message counts by day

## How Memory Works

This system uses a layered memory approach:

1. Short-term memory
   - Recent conversation is retrieved from Redis or MongoDB
2. Long-term memory
   - Session summaries and user lifetime summaries are generated and stored
3. Episodic memory
   - Key facts are extracted and stored as structured memory entries with embeddings
4. Retrieval
   - User queries are compared against episodic facts using embedding similarity for contextual recall
5. Response generation
   - The LLM receives the current message plus relevant memory context before generating a response

## Project Structure

```text
AI-Memory-System---FastAPI-MongoDB-Ollama-LLM/
├── AI_Memory/
│   ├── requirements.txt
│   ├── run_server.py
│   ├── server/
│   │   ├── dbimpl/
│   │   │   └── mongo.py
│   │   ├── routers/
│   │   │   ├── chat.py
│   │   │   ├── introspect.py
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   ├── embeddings.py
│   │   │   ├── memory_logic.py
│   │   │   ├── ollama_client.py
│   │   │   ├── redis_cache.py
│   │   │   └── __init__.py
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── models.py
│   ├── static/
│   └── screenshots/
├── demo_files/
├── models/
├── routes/
├── screenshots/
├── .gitignore
├── package.json
├── package-lock.json
├── server.js
├── README.md
└── ...
```

## Notes

- The `AI_Memory` folder contains the primary FastAPI application and is the recommended starting point.
- The repository also includes additional demo/sample files (`demo_files`, `routes`, `server.js`, etc.) that are not part of the main AI memory service.
- The project is intended as a demonstration of memory-aware conversational AI using local tools and services.

## License

This project is provided as-is for educational and demonstration purposes.

## Contributing

Contributions are welcome. If you want to improve memory retrieval quality, add new endpoints, or improve the static frontend, feel free to open a pull request.

## Troubleshooting

### Ollama connection issues

Make sure Ollama is running:

```bash
ollama serve
```

and confirm the model is installed:

```bash
ollama list
```

### MongoDB connection issues

Check that MongoDB is running locally and the connection string is correct.

### Redis connection issues

Ensure Redis is installed and serving on the expected host/port:

```bash
redis-server
```

## Demo/Example Flow

A typical interaction looks like this:

1. User sends a message through `/api/chat`
2. The app loads recent short-term memory and long-term summaries
3. Relevant episodic facts are retrieved via embedding similarity
4. The LLM composes a response using that context
5. The conversation and summary state are stored back into MongoDB
6. The memory introspection endpoints can be used to inspect what was remembered

This repository is a practical example of adding memory to conversational systems using local, open-source components.
