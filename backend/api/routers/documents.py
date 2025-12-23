# api/routers/documents.py
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import List, Optional
from pydantic import BaseModel
import os
import uuid
from datetime import datetime

router = APIRouter(prefix="/documents", tags=["Documents"])

class DocumentCreate(BaseModel):
    content: str
    metadata: Optional[dict] = None
    domain: str

class DocumentUpdate(BaseModel):
    content: Optional[str] = None
    metadata: Optional[dict] = None

class DocumentResponse(BaseModel):
    id: str
    content: str
    metadata: dict
    domain: str
    created_at: str
    updated_at: str

# In-memory storage (replace with database in production)
documents_db = {}

@router.post("/", response_model=DocumentResponse)
async def create_document(document: DocumentCreate):
    """Create a new document"""
    doc_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    documents_db[doc_id] = {
        "id": doc_id,
        "content": document.content,
        "metadata": document.metadata or {},
        "domain": document.domain,
        "created_at": now,
        "updated_at": now
    }
    
    return DocumentResponse(**documents_db[doc_id])

@router.get("/", response_model=List[DocumentResponse])
async def list_documents(domain: Optional[str] = None, limit: int = 100):
    """List all documents, optionally filtered by domain"""
    docs = list(documents_db.values())
    
    if domain:
        docs = [doc for doc in docs if doc["domain"] == domain]
    
    return [DocumentResponse(**doc) for doc in docs[:limit]]

@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get a specific document by ID"""
    if document_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return DocumentResponse(**documents_db[document_id])

@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(document_id: str, document: DocumentUpdate):
    """Update a document"""
    if document_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")
    
    doc = documents_db[document_id]
    
    if document.content is not None:
        doc["content"] = document.content
    
    if document.metadata is not None:
        doc["metadata"].update(document.metadata)
    
    doc["updated_at"] = datetime.now().isoformat()
    
    return DocumentResponse(**doc)

@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document"""
    if document_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")
    
    del documents_db[document_id]
    return {"message": "Document deleted successfully"}

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    domain: str = "global-development",
    metadata: Optional[str] = None
):
    """Upload a document file"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Read file content
    content = await file.read()
    content_str = content.decode('utf-8')
    
    # Create document
    doc_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    documents_db[doc_id] = {
        "id": doc_id,
        "content": content_str,
        "metadata": {
            "filename": file.filename,
            "content_type": file.content_type,
            **(eval(metadata) if metadata else {})
        },
        "domain": domain,
        "created_at": now,
        "updated_at": now
    }
    
    return DocumentResponse(**documents_db[doc_id])
