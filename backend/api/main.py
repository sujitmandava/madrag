# api/main.py
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import yaml
import os
from typing import List, Optional
from pydantic import BaseModel
from core.ingest import load_documents
from core.embed import get_embedder, generate_embeddings
from core.index import create_index, retrieve
from core.generate import generate_answer
from core.config import DOMAINS_DIR, domain_config_path, resolve_data_path

# Import logging and middleware
from core.logging_config import init_default_logging, get_logger
from api.middleware.logging_middleware import LoggingMiddleware, PerformanceMiddleware, SecurityMiddleware

# Import routers
from api.routers import documents, analytics, admin, logs

# Initialize logging
logger = init_default_logging()
api_logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Madrag RAG API",
    description="A comprehensive RAG (Retrieval-Augmented Generation) API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(PerformanceMiddleware, slow_request_threshold=2.0)
app.add_middleware(SecurityMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Log application startup
api_logger.info("Madrag RAG API starting up", extra={
    'version': '1.0.0',
    'environment': os.getenv('ENVIRONMENT', 'development'),
    'operation': 'app_startup'
})

# Pydantic models for request/response
class QueryRequest(BaseModel):
    question: str
    domain: str = "global-development"
    max_results: Optional[int] = 5

class QueryResponse(BaseModel):
    answer: str
    domain: str
    context_docs: List[str]
    confidence_score: Optional[float] = None

class DocumentRequest(BaseModel):
    content: str
    metadata: Optional[dict] = None

class DocumentResponse(BaseModel):
    id: str
    content: str
    metadata: dict
    created_at: str

class DomainInfo(BaseModel):
    name: str
    config: dict
    document_count: int

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Madrag RAG API is running"}

# Test API endpoint
@app.post ("/test", tags=["Utility"])
async def test_api_call():
    """
    A dummy endpoint for testing frontend-backend connectivity and logging.
    This endpoint performs no real operation but returns a success message.
    """
    api_logger.info("Test API endpoint called", extra={
        'operation': 'test_call',
        'status': 'success'
    })
    
    return {
        "status": "ok",
        "message": "Test API call successful. Backend and logging are operational."
    }

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Madrag RAG API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# Query endpoint (existing functionality)
@app.post("/query", response_model=QueryResponse, tags=["Query"])
async def query_documents(request: QueryRequest):
    """Query documents using RAG pipeline"""
    
    api_logger.info(f"Processing query request", extra={
        'question_length': len(request.question),
        # 'domain': request.domain,
        'max_results': request.max_results,
        'operation': 'query_start'
    })
    
    try:
        # Check domain configuration
        config_path = domain_config_path(request.domain)
        if not config_path.exists():
            api_logger.error(f"Domain configuration not found", extra={
                'domain': request.domain,
                'config_path': str(config_path),
                'operation': 'domain_not_found'
            })
            raise HTTPException(
                status_code=404, 
                detail=f"Domain '{request.domain}' not found"
            )
        
        api_logger.info(f"Loading domain configuration", extra={
            'domain': request.domain,
            'config_path': str(config_path),
            'operation': 'config_loading'
        })
        
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        
        # Load documents
        api_logger.info(f"Loading documents for domain", extra={
            'domain': request.domain,
            'data_path': config.get('data_path', 'unknown'),
            'operation': 'document_loading'
        })
        
        data_path = resolve_data_path(config['data_path'])
        docs = load_documents(str(data_path))
        
        # Initialize embedding model
        api_logger.info(f"Initializing embedding model", extra={
            'domain': request.domain,
            'embedding_model': config.get('embedding_model', 'unknown'),
            'operation': 'embedding_model_init'
        })
        
        embedder = get_embedder(config['embedding_model'])
        
        # Generate document embeddings
        api_logger.info(f"Generating document embeddings", extra={
            'domain': request.domain,
            'document_count': len(docs),
            'operation': 'document_embedding'
        })
        
        doc_embeds = generate_embeddings(embedder, docs)
        
        # Create search index
        api_logger.info(f"Creating search index", extra={
            'domain': request.domain,
            'embedding_count': len(doc_embeds),
            'operation': 'index_creation'
        })
        
        index = create_index(doc_embeds)
        
        # Generate query embedding
        api_logger.info(f"Generating query embedding", extra={
            'domain': request.domain,
            'question': request.question[:100] + "..." if len(request.question) > 100 else request.question,
            'operation': 'query_embedding'
        })
        
        q_vec = generate_embeddings(embedder, [request.question])
        
        # Retrieve similar documents
        api_logger.info(f"Retrieving similar documents", extra={
            'domain': request.domain,
            'k': request.max_results,
            'operation': 'document_retrieval'
        })
        
        idx, scores = retrieve(q_vec, index, k=request.max_results)
        
        # Get top documents based on max_results
        top_docs = idx[0][:request.max_results]
        context_docs = [docs[i] for i in top_docs]
        context = '\n'.join(context_docs)
        
        api_logger.info(f"Retrieved context documents", extra={
            'domain': request.domain,
            'context_doc_count': len(context_docs),
            'context_length': len(context),
            'top_scores': [float(score) for score in scores[0][:3]] if len(scores[0]) > 0 else [],
            'operation': 'context_preparation'
        })
        
        # Generate answer
        api_logger.info(f"Generating answer using LLM", extra={
            'domain': request.domain,
            'llm_model': config.get('llm_model', 'unknown'),
            'context_length': len(context),
            'operation': 'answer_generation'
        })
        
        answer = generate_answer(context, request.question, config['llm_model'])
        
        # Log successful completion
        api_logger.info(f"Query completed successfully", extra={
            'domain': request.domain,
            'answer_length': len(answer),
            'confidence_score': float(scores[0][0]) if len(scores[0]) > 0 else None,
            'operation': 'query_complete'
        })
        
        return QueryResponse(
            answer=answer,
            domain=request.domain,
            context_docs=context_docs,
            confidence_score=float(scores[0][0]) if len(scores[0]) > 0 else None
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions (already logged by middleware)
        raise
    except Exception as e:
        api_logger.error(f"Query processing failed", extra={
            'domain': request.domain,
            'question': request.question[:100] + "..." if len(request.question) > 100 else request.question,
            'error': str(e),
            'operation': 'query_failed'
        }, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

# Get available domains
@app.get("/domains", response_model=List[DomainInfo], tags=["Domains"])
async def get_domains():
    """Get list of available domains"""
    try:
        domains = []
        domains_dir = DOMAINS_DIR
        
        if domains_dir.exists():
            for domain_name in os.listdir(domains_dir):
                domain_path = domains_dir / domain_name
                if domain_path.is_dir():
                    config_path = domain_path / "config.yaml"
                    if config_path.exists():
                        with open(config_path, 'r', encoding='utf-8') as f:
                            config = yaml.safe_load(f)
                        
                        # Count documents in the domain
                        doc_count = 0
                        if 'data_path' in config:
                            data_path = resolve_data_path(config['data_path'])
                            if data_path.exists():
                                doc_count = len(os.listdir(data_path))
                        
                        domains.append(DomainInfo(
                            name=domain_name,
                            config=config,
                            document_count=doc_count
                        ))
        
        return domains
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Get domain details
@app.get("/domains/{domain_name}", response_model=DomainInfo, tags=["Domains"])
async def get_domain(domain_name: str):
    """Get details of a specific domain"""
    try:
        config_path = domain_config_path(domain_name)
        if not config_path.exists():
            raise HTTPException(
                status_code=404, 
                detail=f"Domain '{domain_name}' not found"
            )
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # Count documents
        doc_count = 0
        if 'data_path' in config:
            data_path = resolve_data_path(config['data_path'])
            if data_path.exists():
                doc_count = len(os.listdir(data_path))
        
        return DomainInfo(
            name=domain_name,
            config=config,
            document_count=doc_count
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Search documents endpoint
@app.get("/search", tags=["Search"])
async def search_documents(
    query: str,
    domain: str = "global-development",
    limit: int = 10
):
    """Search for documents without generating answers"""
    try:
        config_path = domain_config_path(domain)
        if not config_path.exists():
            raise HTTPException(
                status_code=404, 
                detail=f"Domain '{domain}' not found"
            )
        
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        data_path = resolve_data_path(config['data_path'])
        docs = load_documents(str(data_path))
        embedder = get_embedder(config['embedding_model'])
        doc_embeds = generate_embeddings(embedder, docs)
        index = create_index(doc_embeds)
        q_vec = generate_embeddings(embedder, [query])
        idx, scores = retrieve(q_vec, index)
        
        # Format results
        results = []
        for i, doc_idx in enumerate(idx[0][:limit]):
            results.append({
                "rank": i + 1,
                "content": docs[doc_idx],
                "similarity_score": float(scores[0][i]) if i < len(scores[0]) else 0.0
            })
        
        return {
            "query": query,
            "domain": domain,
            "results": results,
            "total_found": len(results)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# API statistics endpoint
@app.get("/stats", tags=["Statistics"])
async def get_api_stats():
    """Get API usage statistics"""
    # This is a placeholder - you can implement actual statistics tracking
    return {
        "total_domains": len([d for d in os.listdir(DOMAINS_DIR) if (DOMAINS_DIR / d).is_dir()]) if DOMAINS_DIR.exists() else 0,
        "api_version": "1.0.0",
        "status": "operational"
    }

# Include routers
app.include_router(documents.router)
app.include_router(analytics.router)
app.include_router(admin.router)
app.include_router(logs.router)

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
