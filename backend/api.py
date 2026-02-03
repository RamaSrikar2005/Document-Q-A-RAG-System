"""FastAPI REST API for the Document Q&A system."""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from pathlib import Path
import uuid
import json
from backend.config import settings
from backend.document_processor import PDFProcessor
from backend.vector_store import get_vector_store
from backend.rag_pipeline import RAGPipeline

# Initialize FastAPI app
app = FastAPI(
    title="Document Q&A System",
    description="RAG-based question answering system for PDF documents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
pdf_processor = PDFProcessor()
vector_store = get_vector_store()
# RAG pipeline will be created on-demand to ensure it uses current config
rag_pipeline = None

def get_rag_pipeline():
    """Get or create RAG pipeline instance."""
    global rag_pipeline
    if rag_pipeline is None:
        rag_pipeline = RAGPipeline()
    return rag_pipeline

# In-memory document registry (in production, use a database)
document_registry: Dict[str, Dict] = {}
REGISTRY_FILE = settings.upload_dir / "registry.json"


def load_registry():
    """Load document registry from file."""
    global document_registry
    if REGISTRY_FILE.exists():
        with open(REGISTRY_FILE, 'r') as f:
            document_registry = json.load(f)


def save_registry():
    """Save document registry to file."""
    with open(REGISTRY_FILE, 'w') as f:
        json.dump(document_registry, f, indent=2)


# Load registry on startup
load_registry()


class QueryRequest(BaseModel):
    """Request model for Q&A queries."""
    question: str


class QueryResponse(BaseModel):
    """Response model for Q&A queries."""
    answer: str
    sources: List[Dict[str, Any]]


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Document Q&A System API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /upload",
            "query": "POST /query",
            "documents": "GET /documents",
            "delete": "DELETE /documents/{doc_id}"
        }
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a PDF document.
    
    Args:
        file: PDF file to upload
        
    Returns:
        Document ID and processing status
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        
        # Save uploaded file
        file_path = settings.upload_dir / f"{doc_id}_{file.filename}"
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        # Process PDF
        documents = pdf_processor.process_pdf(file_path)
        
        if not documents:
            raise HTTPException(status_code=400, detail="No text could be extracted from the PDF")
        
        # Add to vector store
        vector_store.add_documents(documents, doc_id)
        
        # Register document
        document_registry[doc_id] = {
            "id": doc_id,
            "filename": file.filename,
            "path": str(file_path),
            "chunks": len(documents)
        }
        save_registry()
        
        return {
            "doc_id": doc_id,
            "filename": file.filename,
            "chunks": len(documents),
            "message": "Document uploaded and processed successfully"
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query documents with a question.
    
    Args:
        request: Query request containing the question
        
    Returns:
        Answer and source citations
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        result = get_rag_pipeline().query(request.question)
        return QueryResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.get("/documents")
async def list_documents():
    """
    List all uploaded documents.
    
    Returns:
        List of document metadata
    """
    return {
        "documents": list(document_registry.values()),
        "count": len(document_registry)
    }


@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """
    Delete a document by ID.
    
    Args:
        doc_id: Document ID to delete
        
    Returns:
        Deletion status
    """
    if doc_id not in document_registry:
        raise HTTPException(status_code=404, detail="Document not found")
    
    try:
        # Get document info
        doc_info = document_registry[doc_id]
        
        # Delete from vector store
        vector_store.delete_documents(doc_id)
        
        # Delete file
        file_path = Path(doc_info["path"])
        if file_path.exists():
            file_path.unlink()
        
        # Remove from registry
        del document_registry[doc_id]
        save_registry()
        
        return {
            "message": f"Document {doc_info['filename']} deleted successfully",
            "doc_id": doc_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
