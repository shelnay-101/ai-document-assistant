from app.storage import save_document, load_document
from io import BytesIO
from fastapi.responses import FileResponse
from app.database import get_history
from app.database import save_conversation
from app.rag import generate_answer
from app.database import search_chunks
from pydantic import BaseModel, Field
from app.database import save_chunks
from app.embeddings import generate_embedding
from app.chunker import chunk_text
from app.pdf_processor import extract_text
from uuid import UUID
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
import logging
from fastapi.responses import JSONResponse
from app.database import get_connection
from app.storage import get_storage_client, BUCKET_NAME



app = FastAPI(title="AI Document Assistant")

logger = logging.getLogger("uvicorn.error")

BASE_DIR = Path(__file__).resolve().parent.parent

class SearchRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=1000
    )
        
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024

@app.get("/")
def home():
    return {
         "message": "Welcome to AI Document Assistant"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
    
@app.get("/ready")
def readiness():
    checks = {
        "database": "unavailable",
        "storage": "unavailable"
    }

    try:
        conn = get_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            checks["database"] = "connected"
        finally:
            conn.close()

    except Exception as error:
        logger.warning(
            "Database check failed: %s",
            type(error).__name__
        )

    try:
        s3 = get_storage_client()
        s3.head_bucket(Bucket=BUCKET_NAME)
        checks["storage"] = "connected"

    except Exception as error:
        logger.warning(
            "Storage check failed: %s",
            type(error).__name__
        )

    ready = all(
        value == "connected"
        for value in checks.values()
    )

    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "status": "ready" if ready else "not ready",
            "services": checks
        }
    )


@app.get("/info")
def info():
    return {
        "name": "AI Document Assistant",
        "version": "1.0.0",
        "environment": "development"
    }
    
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File is too large"
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    document_id = str(uuid4())

    save_document(document_id, contents)

    return {
        "document_id": document_id,
        "filename": file.filename,
        "size_bytes": len(contents),
        "message": "File uploaded successfully"
    }

@app.get("/documents/{document_id}/text")
def get_document_text(document_id: UUID):

    pages = get_document_pages(document_id)

    return {
        "document_id": str(document_id),
        "total_pages": len(pages),
        "pages": pages
    }
    
@app.get("/documents/{document_id}/chunks")
def get_document_chunks(document_id: UUID):
    pages = get_document_pages(document_id)
    chunks = chunk_text(pages)

    return {
        "document_id": str(document_id),
        "total_chunks": len(chunks),
        "chunks": chunks
    }
    
    
@app.post("/documents/{document_id}/embeddings")
def create_document_embeddings(document_id: UUID):
    pages = get_document_pages(document_id)
    chunks = chunk_text(pages)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No readable text found"
        )

    if len(chunks) > 20:
        raise HTTPException(
            status_code=400,
            detail="Use a smaller test document"
        )

    for chunk in chunks:
        chunk["embedding"] = generate_embedding(
            chunk["text"]
        )

    save_chunks(document_id, chunks)

    return {
        "document_id": str(document_id),
        "total_embeddings": len(chunks),
        "message": "Embeddings saved successfully"
    }
    
@app.post("/documents/{document_id}/search")
def search_document(
    document_id: UUID,
    request: SearchRequest
):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    query_vector = generate_embedding(question)

    results = search_chunks(
        document_id,
        query_vector
    )

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No indexed chunks found"
        )

    return {
        "document_id": str(document_id),
        "question": question,
        "results": results
    }
    
@app.post("/documents/{document_id}/ask")
def ask_document(
    document_id: UUID,
    request: SearchRequest
):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    query_vector = generate_embedding(question)

    chunks = search_chunks(
        document_id,
        query_vector
    )

    if not chunks:
        raise HTTPException(
            status_code=404,
            detail="No indexed chunks found"
        )

    answer = generate_answer(question, chunks)
    if not answer:
        raise HTTPException(
            status_code=502,
            detail="AI did not return an answer"
        )
    
    save_conversation(
        document_id,
        question,
        answer,
        chunks
    )

    return {
        "document_id": str(document_id),
        "question": question,
        "answer": answer,
        "sources": chunks
    }

@app.get("/documents/{document_id}/history")
def document_history(document_id: UUID):
    return {
        "document_id": str(document_id),
        "history": get_history(document_id)
    }
    
@app.get("/chat")
def chat_interface():
    return FileResponse(
        BASE_DIR / "frontend" / "index.html"
    )

def get_document_pages(document_id):
    contents = load_document(document_id)

    if contents is not None:
        return extract_text(BytesIO(contents))

    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    if file_path.exists():
        return extract_text(file_path)

    raise HTTPException(
        status_code=404,
        detail="Document not found"
    )
