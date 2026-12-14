# DocuMind — RAG Document Q&A System

A portfolio-style **Retrieval-Augmented Generation (RAG)** Document Q&A system built with **Python 3.13**, **Django 6.1**, **Django REST Framework**, **PyMongo**, **pypdf**, **OpenRouter**, **Docker**, and **Kubernetes**.

Users upload PDFs, the backend extracts/chunks/embeds them, stores vectors in a JSON file (`/data/vectors.json` in containers), and answers natural-language questions with grounded citations via `openai/gpt-4o-mini`.

The original static HTML/CSS/JS frontend is preserved and served by the Django backend. MongoDB remains the application database for users, document metadata, and conversations.

---

## Overview

Users can:

- Sign up / log in (JWT authentication, PBKDF2 password hashing)
- Upload PDF documents (validated, 25 MB limit)
- Extract text (`pypdf`) → split into chunks (900 chars, 150 overlap) → embed (`text-embedding-3-small`, 384d) → store in the file vector store
- Ask questions (topK retrieval, minimum relevance 0.15, max context 7000 chars, last 6 history messages)
- Get grounded answers with source citations (or `I don't know based on the provided documents.`)
- Stream answers via `/ask/stream` (Server-Sent Events)
- Manage documents and conversations (list/delete/rename)

The prompt forces the LLM to answer **only** from retrieved context to reduce hallucination.

---

## Architecture Flow

```text
User Browser (static HTML/JS)
        |
        v
Django + Django REST Framework (Gunicorn, port 8080)
        |
        +---- MongoDB
        |       +-- users
        |       +-- documents
        |       +-- conversations
        |
        +---- FileVectorStore
        |       +-- /data/vectors.json (containers)
        |       +-- ./data/vectors.json (local default)
        |       +-- cosine similarity, userId-filtered search
        |
        +---- OpenRouter
                +-- text embeddings (text-embedding-3-small, 384d)
                +-- GPT-4o-mini (temperature 0.1)
```

**Ingestion:**

```text
PDF → pypdf extractor → paragraph chunker → OpenRouter embedding client
    → FileVectorStore → vectors.json
    → StoredDocument metadata (MongoDB)
```

**Query:**

```text
Question → OpenRouter embedding → FileVectorStore search → cosine similarity
         → topK → prompt builder → OpenRouter GPT-4o-mini → answer + sources
```

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend language |
| Django 6.1 | Web framework, routing, static serving |
| Django REST Framework 3.18 | JSON API, validation, permissions |
| PyMongo 4.20 | MongoDB access |
| PyJWT 2.15 | Stateless JWT authentication |
| pypdf 7.3 | PDF text extraction |
| OpenRouter API | Embeddings + chat completions (`openai/gpt-4o-mini`) |
| WhiteNoise + Gunicorn | Production static asset serving and WSGI server |
| MongoDB Atlas / MongoDB | Persistent application data |
| Docker | Container image |
| Kubernetes | Deployment, Service, Ingress, PVC, ConfigMap/Secret |
| Render | Optional hosted deployment (`render.yaml`) |

---

## Project Structure

```text
documind/
├── manage.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── render.yaml
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
│   ├── authentication.py     # JWT authenticator
│   ├── exceptions.py         # API error envelope
│   ├── mongo.py              # PyMongo client + indexes
│   ├── schema.py             # OpenAPI bearer scheme
│   ├── utils.py
│   └── views.py              # index, favicon, health
├── accounts/
│   ├── jwt.py
│   ├── repository.py
│   ├── serializers.py
│   ├── services.py
│   ├── views.py
│   └── urls.py
├── documents/
│   ├── repository.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── services/
│       ├── pdf.py
│       ├── chunker.py
│       ├── embeddings.py
│       ├── vector_store.py
│       └── ingestion.py
├── chat/
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── services/
│       ├── prompt.py
│       ├── llm.py
│       └── qa.py
├── conversations/
│   ├── repository.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── static/                   # unchanged frontend: HTML, CSS, JS, favicon
├── tests/
│   ├── test_api.py
│   └── test_chunker.py
└── k8s/
    ├── namespace.yaml
    ├── configmap.yaml
    ├── secret.example.yaml
    ├── pvc.yaml
    ├── deployment.yaml
    ├── service.yaml
    ├── ingress.yaml
    └── kustomization.yaml
```

---

## RAG Pipeline

1. **PDF Upload** — `POST /upload` validates that a non-empty `.pdf` file was provided.
2. **Text Extraction** — `pypdf.PdfReader` extracts page text and normalizes whitespace/newlines.
3. **Chunking** — paragraphs are packed to `RAG_CHUNK_SIZE` (900) with `RAG_CHUNK_OVERLAP` (150).
4. **Embeddings** — each chunk is sent to `POST {OPENROUTER_BASE_URL}/embeddings`.
5. **File Storage** — `FileVectorStore` appends vectors and atomically persists to `VECTOR_FILE_PATH`. A re-entrant lock serializes writes.
6. **Question Embedding** — the same embedding model embeds the query.
7. **Cosine Search** — vectors are filtered by `userId`, scored, sorted, and limited to `topK`.
8. **Prompt** — context is capped at `RAG_MAX_CONTEXT_CHARS`, plus the last six history messages.
9. **LLM** — `POST {OPENROUTER_BASE_URL}/chat/completions` in normal or streaming mode.
10. **Grounded Response** — returns an answer plus source chunks; no relevant chunks returns the fixed fallback answer.

User isolation: a user only retrieves vectors belonging to their own `userId`.

---

## API Endpoints

All except `/api/auth/**`, static assets, `/actuator/health`, and Swagger require `Authorization: Bearer <JWT>`.

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/signup` | No | `{email, name, password(min 6)}` → `{token, email, name}` (201) |
| POST | `/api/auth/login` | No | `{email, password}` → `{token, email, name}` |
| POST | `/upload` | JWT | multipart `file` (PDF) → `{documentId, fileName, chunksStored}` |
| POST | `/upload/multi` | JWT | multipart `files` → list of upload responses |
| POST | `/ask` | JWT | `{question, topK(1-20), history}` → `{answer, sources}` |
| POST | `/ask/stream` | JWT | Same body, `text/event-stream` with `{"content":...}` / `{"sources":...}` / `[DONE]` |
| GET | `/api/documents` | JWT | List the current user's documents |
| DELETE | `/api/documents/{documentId}` | JWT | Delete a document and its vectors |
| GET | `/api/conversations` | JWT | List conversations, newest updated first |
| POST | `/api/conversations` | JWT | Create a conversation (default title `New Chat`) |
| PATCH | `/api/conversations/{id}` | JWT | Rename a conversation |
| DELETE | `/api/conversations/{id}` | JWT | Delete a conversation |
| GET | `/`, `/login.html`, `/signup.html`, `/css/**`, `/js/**` | No | Frontend |
| GET | `/actuator/health` | No | `{"status":"UP"}` |
| GET | `/swagger-ui/` | No | Swagger UI |
| GET | `/v3/api-docs/` | No | OpenAPI schema |

Errors use a consistent envelope:

```json
{
  "timestamp": "2026-01-01T12:00:00+00:00",
  "status": 400,
  "message": "email Enter a valid email address."
}
```

---

## Local Setup

### Prerequisites

- Python 3.12+ (3.13 recommended)
- MongoDB (local or Atlas)
- OpenRouter API key

### 1. Create a virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
copy .env.example .env    # Windows
cp .env.example .env      # macOS / Linux
```

Generate fresh signing secrets:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"  # SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"  # JWT_SECRET
```

Edit `.env`:

```text
MONGO_URI=mongodb+srv://user:pass@cluster.example.mongodb.net/quickbite
OPENROUTER_API_KEY=sk-or-v1-...
JWT_SECRET=<generated-48-byte-value>
SECRET_KEY=<generated-64-byte-value>
VECTOR_FILE_PATH=./data/vectors.json
```

`SECRET_KEY` and `JWT_SECRET` are required outside `DEBUG`/tests. The app fails fast at startup if either is missing, so a production container can never silently use a known fallback. Changing `JWT_SECRET` invalidates existing tokens and forces users to log in again.

### 4. Run locally

```bash
python manage.py runserver 0.0.0.0:8080
```

Open `http://localhost:8080`. Swagger is at `http://localhost:8080/swagger-ui/`.

The first run creates `./data/vectors.json` automatically (or uses `VECTOR_FILE_PATH`).

No Django migrations are required: application data lives in MongoDB. Django's SQLite database is only used for framework internals.

---

## Tests

```bash
python manage.py test tests -v 2
```

The suite covers chunking, PDF normalization, static/frontend wiring, health checks, JWT rejection, and API error envelopes without requiring MongoDB or OpenRouter.

---

## Security

- `.env`, `.env.*` (except `.env.example`), `k8s/secret.yaml`, `db.sqlite3`, `data/`, `staticfiles/`, `media/`, and `.venv/` are gitignored.
- No API keys, MongoDB credentials, or signing secrets are committed. Generate fresh values for every environment:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(64))"  # SECRET_KEY
  python -c "import secrets; print(secrets.token_urlsafe(48))"  # JWT_SECRET
  ```
- The app refuses to start outside `DEBUG`/tests when `SECRET_KEY` or `JWT_SECRET` is missing.
- `k8s/kustomization.yaml` expects `k8s/secret.yaml`. Create it from `k8s/secret.example.yaml`; the real file is gitignored.
- Render secret variables are declared with `sync: false` in `render.yaml`.
- If a secret is ever exposed, rotate it immediately. If it is in Git history, purge it with `git filter-repo` or BFG and force-push.
- Add `gitleaks` or `trufflehog` to CI to catch future leaks.

---

## Docker

```bash
docker build -t documind/rag-backend:latest .
docker run --rm -p 8080:8080 \
  -e MONGO_URI="mongodb://host.docker.internal:27017/quickbite" \
  -e OPENROUTER_API_KEY="sk-or-v1-..." \
  -e JWT_SECRET="your-48-char-secret" \
  -e SECRET_KEY="your-django-secret" \
  -v documind_data:/data \
  -e VECTOR_FILE_PATH=/data/vectors.json \
  documind/rag-backend:latest
```

The image runs Gunicorn with **one worker and four threads**. Keep one worker while the vector index is a per-process JSON file; use a shared vector database before scaling workers or pods.

---

## Kubernetes

1. Build and push the image:

```bash
docker build -t <registry>/documind/rag-backend:latest .
docker push <registry>/documind/rag-backend:latest
```

2. Copy the example secret and fill in real values:

```bash
cp k8s/secret.example.yaml k8s/secret.yaml
# edit k8s/secret.yaml
```

`k8s/secret.yaml` is gitignored and required by `k8s/kustomization.yaml`; the example file is only a template.

3. Point `k8s/kustomization.yaml` at your image, then apply:

```bash
kubectl apply -k k8s
```

The manifests create:

- a `documind` namespace
- a ConfigMap for non-secret settings
- a Secret for MongoDB, OpenRouter, and signing keys
- a 1 GiB PVC mounted at `/data` for `vectors.json`
- a single-replica Deployment with health probes
- a ClusterIP Service and an Nginx Ingress with SSE-friendly buffering disabled

Update the Ingress host (`documind.example.com`) before deploying.

---

## Deploy to Render

`render.yaml` builds the Dockerfile and exposes the service on Render. Set these environment variables in the Render dashboard:

```text
MONGO_URI=mongodb+srv://...
OPENROUTER_API_KEY=sk-or-v1-...
JWT_SECRET=<generated-48-byte-value>
SECRET_KEY=<generated-64-byte-value>
VECTOR_FILE_PATH=/data/vectors.json
```

Use the generation commands from the Security section for `JWT_SECRET` and `SECRET_KEY`.

Render sets `PORT` automatically; the container binds to it through Gunicorn.

**Note:** Render Free has an ephemeral filesystem. If the service restarts or redeploys, `/data/vectors.json` is lost and PDFs must be re-uploaded. MongoDB data (users, document metadata, conversations) persists.

---

## Why This Project Matters

- REST API with JWT authentication and MongoDB
- PDF processing, chunking, and embedding design
- File-based vector store with cosine similarity and per-user isolation
- RAG prompt engineering and grounded answers
- Server-Sent Events streaming
- Clean service/repository separation and OpenAPI documentation
- Containerized deployment with Kubernetes manifests

Suitable for document search, knowledge-base assistants, and interview showcases.

---

## Limitations (Intentional for Portfolio Scope)

- File-based vectors with a linear scan, not a production vector database.
- One Gunicorn worker / one Kubernetes replica because the index is process-local.
- 384-dimensional truncated embeddings from OpenRouter.
- Render Free filesystem is ephemeral.

For production, consider Qdrant/Weaviate/pgvector, a persistent shared volume or managed vector DB, reranking, and asynchronous ingestion.

---

## License

For learning, experimentation, and portfolio use.
