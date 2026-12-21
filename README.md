
# AI Document Assistant

A containerized Retrieval-Augmented Generation (RAG)
application that allows users to upload PDF documents,
ask questions and receive AI-generated answers with
source page references.

## Features

- PDF upload and basic file validation
- PDF text extraction and overlapping text chunking
- Gemini AI embeddings
- Semantic search using PostgreSQL and pgvector
- RAG-based question answering
- Persistent conversation history
- S3-compatible object storage
- Web-based chat interface
- Docker Compose orchestration
- Health and readiness checks
- Automated testing and GitHub Actions CI

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| AI | Google Gemini |
| Database | PostgreSQL |
| Vector search | pgvector |
| PDF processing | pypdf |
| Object storage | SeaweedFS, Boto3 |
| Frontend | HTML, CSS, JavaScript |
| Infrastructure | Docker, Docker Compose |
| Testing | pytest |
| CI | GitHub Actions |

## System Architecture

```mermaid
flowchart LR
    U[User Browser] <--> A[FastAPI]
    A <--> S[S3-compatible Storage]
    A <--> D[PostgreSQL + pgvector]
    A <--> G[Gemini API]
```

## RAG Pipeline

1. Upload a PDF to object storage.
2. Extract text from PDF pages.
3. Split text into overlapping chunks.
4. Generate embeddings using Gemini.
5. Store embeddings in PostgreSQL.
6. Convert a user's question into an embedding.
7. Retrieve relevant document chunks.
8. Generate an answer using the retrieved context.
9. Save the conversation history.

## Installation

### Prerequisites

- Git
- Docker Desktop with Docker Compose
- Gemini API key

### Clone the repository

```bash
git clone https://github.com/James-boot-debug/ai-document-assistant.git
cd ai-document-assistant
```

### Configure environment variables

For Windows PowerShell:

```powershell
$env:GEMINI_API_KEY = Read-Host "Enter Gemini API key"
$env:POSTGRES_PASSWORD = Read-Host "Enter database password"
```

### Prepare persistent storage

```powershell
docker volume create ai-doc-pgdata
```

### Start the application

```bash
docker compose up -d --build
```

### Access the application

- Chat interface: http://127.0.0.1:8001/chat
- API documentation: http://127.0.0.1:8001/docs
- Health check: http://127.0.0.1:8001/health
- Readiness check: http://127.0.0.1:8001/ready

## Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run automated tests:

```bash
python -m pytest -v
```

## Continuous Integration

GitHub Actions automatically installs dependencies,
runs automated tests and builds the Docker image
on pushes and pull requests to the main branch.

## Limitations

- Designed for local, single-user development.
- Uses local S3-compatible storage rather than
  a deployed Amazon S3 bucket.
- Gemini API usage is subject to free-tier quotas.
- AI-generated answers and citations require verification.
- Authentication and production cloud deployment
  are planned future improvements.
  
## Application Screenshots

### AI Document Assistant

![Chat Interface](docs/chat-interface.png)

### FastAPI Documentation

![Swagger API](docs/swagger-api.png)

### Service Readiness

![Readiness](docs/readiness.png)

### CI Pipeline

![CI Pipeline](docs/ci-pipeline.png)

## Author

James

GitHub: https://github.com/James-boot-debug
