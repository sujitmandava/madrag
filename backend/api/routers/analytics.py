# api/routers/analytics.py
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
import json

router = APIRouter(prefix="/analytics", tags=["Analytics"])

class QueryAnalytics(BaseModel):
    query: str
    domain: str
    timestamp: str
    response_time: float
    confidence_score: Optional[float] = None

class AnalyticsResponse(BaseModel):
    total_queries: int
    queries_by_domain: Dict[str, int]
    average_response_time: float
    top_queries: List[Dict[str, Any]]
    queries_last_24h: int

# In-memory analytics storage (replace with database in production)
analytics_db = []

@router.post("/track-query")
async def track_query(analytics: QueryAnalytics):
    """Track a query for analytics"""
    analytics_db.append(analytics.dict())
    return {"message": "Query tracked successfully"}

@router.get("/stats", response_model=AnalyticsResponse)
async def get_analytics_stats():
    """Get analytics statistics"""
    if not analytics_db:
        return AnalyticsResponse(
            total_queries=0,
            queries_by_domain={},
            average_response_time=0.0,
            top_queries=[],
            queries_last_24h=0
        )
    
    # Calculate statistics
    total_queries = len(analytics_db)
    
    # Queries by domain
    domain_counts = {}
    for query in analytics_db:
        domain = query["domain"]
        domain_counts[domain] = domain_counts.get(domain, 0) + 1
    
    # Average response time
    avg_response_time = sum(q["response_time"] for q in analytics_db) / total_queries
    
    # Top queries
    query_counts = {}
    for query in analytics_db:
        q = query["query"]
        query_counts[q] = query_counts.get(q, 0) + 1
    
    top_queries = [
        {"query": q, "count": c} 
        for q, c in sorted(query_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    ]
    
    # Queries in last 24 hours
    now = datetime.now()
    yesterday = now - timedelta(days=1)
    recent_queries = [
        q for q in analytics_db 
        if datetime.fromisoformat(q["timestamp"]) > yesterday
    ]
    
    return AnalyticsResponse(
        total_queries=total_queries,
        queries_by_domain=domain_counts,
        average_response_time=avg_response_time,
        top_queries=top_queries,
        queries_last_24h=len(recent_queries)
    )

@router.get("/queries")
async def get_recent_queries(limit: int = 50):
    """Get recent queries"""
    return analytics_db[-limit:]

@router.get("/performance")
async def get_performance_metrics():
    """Get performance metrics"""
    if not analytics_db:
        return {"message": "No data available"}
    
    response_times = [q["response_time"] for q in analytics_db]
    
    return {
        "average_response_time": sum(response_times) / len(response_times),
        "min_response_time": min(response_times),
        "max_response_time": max(response_times),
        "total_queries": len(analytics_db)
    }
