# 🧠 Personal AI Research Agent

A full-stack, multi-modal AI research assistant that acts as your personal knowledge hub. It combines **RAG (Retrieval-Augmented Generation)**, **web search**, **Google Drive integration**, and a **Swarm Aggregator** to answer complex questions grounded in your own documents and research notes.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 **JWT Authentication** | Register/Login with secure JWT tokens (30-day expiry) |
| 📚 **Notebook Management** | Organize research into isolated notebooks |
| 📄 **Document Ingestion** | Upload PDFs and get them indexed via FAISS vector store |
| 🔍 **RAG Retrieval** | Retrieve relevant chunks from your documents using semantic search |
| 🌐 **Web Search** | DuckDuckGo-powered real-time web search tool |
| 🤖 **Swarm Aggregation** | Multi-agent answer aggregation via LangGraph |
| 🧠 **Memory System** | Thread memory, chat history, summaries, and research state |
| 🗂️ **Google Drive Sync** | Browse and ingest files directly from your Google Drive |
| 🎧 **Audio Overview** | AI-generated audio summaries of research sessions |
| 📊 **Auto-Summarization** | Automatic thread pruning + research state promotion |

---

## 🏗️ Architecture

```
personal-ai-agent/
├── backend/                    # FastAPI Python backend
│   ├── app/
│   │   ├── main.py             # FastAPI app entry point & CORS config
│   │   ├── config.py           # Environment variables & secrets
│   │   ├── api/                # REST API route handlers
│   │   │   ├── auth.py         # /auth - Register, Login, Me
│   │   │   ├── query.py        # /query - Main AI query pipeline
│   │   │   ├── ingest.py       # /ingest - PDF upload & indexing
│   │   │   ├── memory.py       # /memory - Notebooks, threads, history
│   │   │   ├── drive.py        # /drive - Google Drive integration
│   │   │   └── mcp.py          # /mcp - MCP schema endpoint
│   │   ├── services/           # Core business logic
│   │   │   ├── planner.py      # Intent-aware query planner
│   │   │   ├── tool_dispatcher.py # MCP tool dispatcher
│   │   │   ├── prompt_builder.py  # Context-aware prompt builder
│   │   │   ├── llm_client.py   # Groq/Gemini LLM client
│   │   │   ├── ingest_service.py  # PDF chunking & embedding
│   │   │   └── drive_service.py   # Google Drive OAuth service
│   │   ├── memory/             # In-memory & persistent stores
│   │   │   ├── thread_store.py # Per-session message threads
│   │   │   ├── chat_store.py   # Chat history & summaries
│   │   │   ├── cache_store.py  # RAG context cache
│   │   │   ├── chunk_store.py  # FAISS vector chunk store
│   │   │   ├── notebook_store.py # Notebook & research state
│   │   │   ├── redis_manager.py  # Redis connection manager
│   │   │   └── user_store.py   # User accounts (JSON-based)
│   │   ├── models/             # Pydantic data models
│   │   │   ├── mcp.py          # MCPToolCall model
│   │   │   └── memory_models.py # ContextChunk, Notebook models
│   │   └── tools/              # Agent tool implementations
│   ├── agent/                  # LangGraph agent definitions
│   ├── rag_data/               # FAISS index storage (auto-created)
│   ├── uploaded_files/         # Uploaded PDF storage (auto-created)
│   ├── requirements.txt        # Python dependencies
│   └── run_server.py           # Server startup script
│
└── frontend/                   # React + Vite frontend
    ├── src/
    │   ├── App.jsx             # Root app with routing & auth state
    │   ├── components/
    │   │   ├── LoginPage.jsx   # Authentication UI
    │   │   ├── ChatInterface.jsx # Main AI chat interface
    │   │   ├── Sidebar.jsx     # Notebook & session sidebar
    │   │   ├── NotebookManager.jsx # Create/manage notebooks
    │   │   ├── DriveManager.jsx # Google Drive file browser
    │   │   └── AudioOverview.jsx # AI audio summary player
    │   ├── lib/                # Utilities & API client
    │   └── index.css           # Global styles (Tailwind)
    ├── package.json
    └── vite.config.js
```

---

## 🔄 Query Pipeline

```
User Query
    │
    ▼
┌─────────────┐
│   Planner   │ ← Intent detection (Web/RAG/State/Summary)
└──────┬──────┘
       │
  ┌────┴──────────────┐
  │                   │
  ▼                   ▼
RAG Tool         Web Search Tool
(FAISS)          (DuckDuckGo)
  │                   │
  └────────┬──────────┘
           │
           ▼
  ┌─────────────────┐
  │ Swarm Aggregator│ ← Multi-agent consensus (LangGraph)
  └────────┬────────┘
           │
           ▼
  ┌─────────────────┐
  │  Prompt Builder │ ← Grounded prompt with context + research state
  └────────┬────────┘
           │
           ▼
  ┌─────────────────┐
  │   LLM (Groq /   │ ← Final answer generation
  │    Gemini)      │
  └────────┬────────┘
           │
           ▼
  ┌─────────────────┐
  │  Thread Memory  │ ← Store response + auto-summarize if needed
  └─────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites

- **Python** 3.10+
- **Node.js** 18+ and npm
- **Redis** (for session/memory management)
- API keys for **Groq**, **HuggingFace**, and optionally **Gemini**

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/personal-ai-agent.git
cd personal-ai-agent
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env       # Windows
# cp .env.example .env        # macOS/Linux
# Edit .env and fill in your API keys (see Environment Variables section)
```

### 3. Start Redis

```bash
# Using Docker (recommended)
docker run -d -p 6379:6379 redis:alpine

# Or install Redis locally and run:
redis-server
```

### 4. Start the Backend

```bash
# From the backend/ directory
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.  
Interactive API docs: `http://localhost:8000/docs`

### 5. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`.

---

## ⚙️ Environment Variables

Copy `backend/.env.example` to `backend/.env` and fill in the values:

```env
# === LLM API Keys ===
GROQ_API_KEY=your_groq_api_key_here
HUGGINGFACEHUB_API_TOKEN=your_huggingface_token_here
GEMINI_API_KEY=your_gemini_api_key_here        # Optional

# === Redis Configuration ===
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# === Google Drive Integration (Optional) ===
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/drive/callback

# === JWT Security ===
# If not set, a random secret is generated on each server restart
# For persistent sessions across restarts, set this:
JWT_SECRET=your_random_secret_key_here
```

### Getting API Keys

| Service | URL | Notes |
|---|---|---|
| Groq | https://console.groq.com | Free tier available (fast inference) |
| HuggingFace | https://huggingface.co/settings/tokens | Used for embeddings |
| Gemini | https://aistudio.google.com/apikey | Optional, for Gemini LLM |
| Google OAuth | https://console.cloud.google.com | For Google Drive integration |

---

## 📡 API Reference

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/register` | Create a new user account |
| `POST` | `/auth/login` | Login and receive JWT token |
| `GET` | `/auth/me` | Get current user info (requires Bearer token) |

### Query

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/query/` | Run an AI query through the full pipeline |

**Request body:**
```json
{
  "user_id": "string",
  "session_id": "string",
  "notebook_id": "string",
  "query": "string"
}
```

### Document Ingestion

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/ingest/upload` | Upload and index a PDF file |

### Memory

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/memory/notebooks` | List all notebooks for a user |
| `POST` | `/memory/notebook` | Create a new notebook |
| `GET` | `/memory/thread/{session_id}` | Get a session's message thread |
| `GET` | `/memory/chat/{session_id}` | Get full chat history |

### Google Drive

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/drive/auth-url` | Get Google OAuth URL |
| `GET` | `/drive/callback` | OAuth callback handler |
| `GET` | `/drive/files` | List Drive files |
| `POST` | `/drive/ingest` | Ingest a Drive file into a notebook |

---

## 🧠 AI Components

### Planner (`SimplePlanner`)

The planner uses **keyword-based intent detection** to route queries:

| Intent | Keywords | Tools Selected |
|---|---|---|
| Web Search | search, find, latest, recent, news | `web_search_tool` |
| Document Query | document, pdf, from my, in the paper | `rag_tool` → `aggregator_tool` |
| Research State | next step, status, progress | Answer from state (no tools) |
| Default | anything else | `rag_tool` → `aggregator_tool` |

### Memory Architecture

| Store | Purpose | Backend |
|---|---|---|
| `thread_store` | Short-term conversation messages | Redis |
| `chat_store` | Persistent chat history + summaries | Redis |
| `cache_store` | RAG retrieved context per session | In-memory |
| `chunk_store` | Document embedding chunks | FAISS (disk) |
| `notebook_store` | Research state and notebooks | Redis |
| `user_store` | User accounts | JSON file |

### Auto-Summarization

When a conversation thread exceeds **10 messages**, the system automatically:
1. Summarizes the thread using the LLM
2. Extracts key `facts`, `insights`, `open_questions`, and `next_steps`
3. Promotes them to the notebook's **Research State**
4. Prunes the thread (keeps last 2 messages)

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** — REST API framework
- **LangChain** + **LangGraph** — Agent orchestration & Swarm
- **FAISS** — Vector similarity search
- **Groq** — Ultra-fast LLM inference (Mixtral, LLaMA)
- **Google Gemini** — Alternative LLM (optional)
- **HuggingFace** — Sentence embeddings
- **Redis** — Session and memory persistence
- **PyPDF** — PDF parsing & text extraction
- **DuckDuckGo Search** — Real-time web search

### Frontend
- **React 19** — UI framework
- **Vite** — Build tool and dev server
- **Tailwind CSS** — Utility-first styling
- **Axios** — HTTP client
- **Lucide React** — Icon library

---

## 🔧 Development

### Running Tests (Backend)

```bash
cd backend
python -m pytest test_*.py -v
```

Available test files:
- `test_rag_e2e.py` — End-to-end RAG pipeline test
- `test_chunk_store.py` — Vector store tests
- `test_gemini.py` — Gemini LLM integration test
- `test_groq.py` — Groq LLM integration test
- `test_web_search.py` — Web search tool test
- `test_conversational.py` — Conversational flow test
- `test_swarm.py` — Swarm aggregator test

### Linting (Frontend)

```bash
cd frontend
npm run lint
```

### Building for Production (Frontend)

```bash
cd frontend
npm run build
# Output is in dist/
```

---

## 📁 Data Storage

| Directory | Purpose | Git Ignored |
|---|---|---|
| `backend/venv/` | Python virtual environment | ✅ Yes |
| `backend/.env` | Secret API keys | ✅ Yes |
| `backend/rag_data/` | FAISS vector index | ✅ Yes |
| `backend/uploaded_files/` | Uploaded PDFs | ✅ Yes |
| `backend/users.json` | User accounts | ✅ Yes |
| `frontend/node_modules/` | Node dependencies | ✅ Yes |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [LangChain](https://www.langchain.com/) for the agent framework
- [Groq](https://groq.com/) for blazing-fast LLM inference
- [FAISS](https://github.com/facebookresearch/faiss) by Meta AI for vector search
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent Python API framework
