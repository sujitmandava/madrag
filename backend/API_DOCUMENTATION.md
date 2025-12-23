# Madrag RAG API Documentation

## Overview
This is a comprehensive RESTful API for the Madrag RAG (Retrieval-Augmented Generation) system. The API is built with FastAPI and provides endpoints for querying documents, managing domains, analytics, and administration.

## Base URL
- Development: `http://localhost:8000`
- Production: `http://your-domain.com/api`

## API Endpoints

### 🔍 Query Endpoints

#### POST `/query`
Query documents using RAG pipeline
```json
{
  "question": "What is climate change?",
  "domain": "global-development",
  "max_results": 5
}
```

#### GET `/search`
Search documents without generating answers
- Parameters: `query`, `domain`, `limit`

### 📁 Domain Management

#### GET `/domains`
Get list of available domains

#### GET `/domains/{domain_name}`
Get details of a specific domain

### 📄 Document Management

#### POST `/documents/`
Create a new document
```json
{
  "content": "Document content here",
  "metadata": {"author": "John Doe"},
  "domain": "global-development"
}
```

#### GET `/documents/`
List all documents (with optional domain filter)

#### GET `/documents/{document_id}`
Get a specific document

#### PUT `/documents/{document_id}`
Update a document

#### DELETE `/documents/{document_id}`
Delete a document

#### POST `/documents/upload`
Upload a document file

### 📊 Analytics

#### POST `/analytics/track-query`
Track a query for analytics
```json
{
  "query": "What is AI?",
  "domain": "global-development",
  "timestamp": "2024-01-01T12:00:00",
  "response_time": 1.5,
  "confidence_score": 0.85
}
```

#### GET `/analytics/stats`
Get analytics statistics

#### GET `/analytics/queries`
Get recent queries

#### GET `/analytics/performance`
Get performance metrics

### ⚙️ Admin

#### GET `/admin/status`
Get system status

#### POST `/admin/domains`
Create a new domain
```json
{
  "name": "new-domain",
  "config": {
    "data_path": "/path/to/data",
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "llm_model": "gpt-3.5-turbo"
  }
}
```

#### PUT `/admin/domains/{domain_name}`
Update domain configuration

#### DELETE `/admin/domains/{domain_name}`
Delete a domain

#### GET `/admin/logs`
Get system logs

#### POST `/admin/backup`
Create a system backup

### 🏥 Health & Info

#### GET `/health`
Health check endpoint

#### GET `/`
Root endpoint with API information

#### GET `/stats`
Get API usage statistics

## Response Models

### QueryResponse
```json
{
  "answer": "Generated answer",
  "domain": "global-development",
  "context_docs": ["doc1", "doc2"],
  "confidence_score": 0.85
}
```

### DocumentResponse
```json
{
  "id": "uuid",
  "content": "Document content",
  "metadata": {"author": "John"},
  "domain": "global-development",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:00"
}
```

### DomainInfo
```json
{
  "name": "global-development",
  "config": {...},
  "document_count": 150
}
```

## Error Handling

All endpoints return appropriate HTTP status codes:
- `200`: Success
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

Error responses include a `detail` field with error information.

## Authentication

Currently, the API is open (no authentication). For production, implement:
- API keys
- JWT tokens
- OAuth2

## Rate Limiting

Consider implementing rate limiting for production use.

## Interactive Documentation

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## Adding New Endpoints

1. Create a new router file in `api/routers/`
2. Define your endpoints with proper typing
3. Import and include the router in `main.py`
4. Add proper error handling
5. Update this documentation

## Example Usage

```python
import requests

# Query documents
response = requests.post("http://localhost:8000/query", json={
    "question": "What is sustainable development?",
    "domain": "global-development"
})

# Get domains
domains = requests.get("http://localhost:8000/domains")

# Create document
doc = requests.post("http://localhost:8000/documents/", json={
    "content": "New document content",
    "domain": "global-development"
})
```
