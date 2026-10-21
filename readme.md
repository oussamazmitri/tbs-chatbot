## What this is

`tbs-chatbot` is an AI-powered academic assistant for Tunis Business School (TBS) students. It answers questions about university regulations, courses, GPA, registration, academic procedures, specializations, transportation, and student services using a retrieval-augmented generation (RAG) pipeline backed by TBS-specific documents.

The project provides a React chat interface with user registration/login and a Flask backend that searches embedded university content, reuses similar previous questions, and generates context-constrained responses through an LLM.

### Stack

- **Language(s):** Python, JavaScript/JSX, Jupyter Notebook
- **Framework / runtime:** Flask backend, React 19 with Vite frontend
- **Database:** SQLite with SQLAlchemy and Flask-Migrate
- **Notable libraries:** FAISS for vector search, Google Generative AI embeddings, OpenRouter LLM API, Axios, Framer Motion

## How it's organized

```text
backend/
  app.py                 Flask application entry point
  api/                   Authentication, user, and prompt endpoints
  core/                  RAG retrieval, prompt processing, and response generation
  database/              SQLAlchemy database setup and models
  embedding/             Gemini-based query embedding
  services/              Caching, similarity matching, and utility functions
  tests/                 Backend tests

frontend/
  src/App.jsx             React routing and protected chat route
  src/components/Auth.jsx Login and registration interface
  src/components/ChatInterface.jsx
                          Interactive TBS chatbot interface
  package.json            Frontend scripts and dependencies

etl/
  embedding.ipynb        Generate document embeddings and FAISS indexes
  json_file_cleaner.ipynb
                          Clean and prepare source JSON data
  text_cleaner.ipynb     Text-processing experiments

embedding.ipynb           Embedding and semantic-search experiments
test.ipynb                General experimentation notebook
```

**How it fits together:** Users authenticate through the React frontend, which sends requests to Flask endpoints. The backend normalizes the question, checks for similar cached prompts, generates an embedding for new questions, retrieves relevant TBS knowledge chunks from a FAISS index, and sends that context to an LLM for response generation. Conversations and reusable prompt/response data are stored in SQLite through the `User`, `Session`, `Prompt`, and `Exchange` models.

## How to run it

The repository does not include a root README or dependency manifest for the Python backend, so the backend dependencies must be installed manually.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend uses Vite and exposes login, registration, and chat routes.

### Backend

Install the Python dependencies used by the source files, then run:

```bash
cd backend
python app.py
```

The backend expects environment variables for the embedding and LLM services, including:

```text
embedding_api_key
api_key
```

The RAG implementation also currently references local Windows paths for the TBS JSON knowledge base and FAISS embedding index, so those paths must be replaced with valid paths on the deployment machine before the application can run successfully.

### ETL and indexing

The notebooks in `etl/` can be used to clean source data, generate Gemini embeddings, and build the FAISS index used for semantic retrieval.

## Try asking

- “How does `prompt_manag.py` decide whether to use a cached answer or generate a new one?”
- “What changes are needed to replace the hard-coded FAISS and JSON paths in `rag_engine.py`?”
- “How should I configure the React frontend to call the Flask `/auth`, `/prompt`, and `/user` endpoints?”
