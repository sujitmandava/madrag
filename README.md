# MADRAG - Modular Adaptive Domain RAG
A lightweight, modular RAG system where each domain (e.g., global_dev, healthcare, finance) can plug in its own dataset and config file.

## Run API
```bash
uvicorn api.main:app --reload
```

Query example:
```bash
curl -X POST 'http://localhost:8000/query?question=What%20is%20the%20poverty%20rate%20in%20India%3F&domain=global_dev'
```
"""

## Architecture
```
                        ┌───────────────┐
                        │      UI       │
                        │  (React/Vue)  │
                        └──────┬────────┘
                               │ HTTP/REST
                               ▼
                  ┌─────────────────────────┐
                  │ Load Balancer / Reverse │
                  │ Proxy (NGINX)           │
                  └──────────┬──────────────┘
                             │
           ┌─────────────────┴─────────────────┐
           │                                   │
 ┌─────────────────────┐           ┌──────────────────────┐
 │ Backend API         │           │ Monitoring / Logs    │
 │ (FastAPI/Django)    │           │ Grafana + Alloy +    │
 │ Gunicorn/Uvicorn    │           │ Loki                 │
 │                     │           └──────────────────────┘
 │ - LLM API Calls     │
 │ - Base Prompts /    │
 │   Instructions      │
 │ - RAG Integration   │
 │   • Query Embedding │
 │   • Vector Search   │
 │ - Business Logic    │
 └─────────┬───────────┘
           │
           ▼
 ┌─────────────────────┐
 │ Knowledge / RAG DB  │
 │ (Postgres, MySQL,   │
 │  or Vector DB e.g., │
 │  Pinecone, Weaviate)│
 │ - Documents         │
 │ - Embeddings        │
 └─────────────────────┘
 ```
