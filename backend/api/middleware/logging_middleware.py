# api/middleware/logging_middleware.py
import time
import uuid
import logging
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from core.logging_config import get_logger

logger = get_logger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for comprehensive API request/response logging"""
    
    def __init__(self, app, log_requests: bool = True, log_responses: bool = True):
        super().__init__(app)
        self.log_requests = log_requests
        self.log_responses = log_responses
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Add request ID to request state
        request.state.request_id = request_id
        
        # Log request
        if self.log_requests:
            await self._log_request(request, request_id)
        
        # Process request
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response
            if self.log_responses:
                await self._log_response(request, response, request_id, process_time)
            
            return response
            
        except Exception as e:
            # Calculate processing time for errors
            process_time = time.time() - start_time
            
            # Log error
            await self._log_error(request, e, request_id, process_time)
            
            # Return error response
            return JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error",
                    "request_id": request_id
                }
            )
    
    async def _log_request(self, request: Request, request_id: str):
        """Log incoming request details"""
        
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Get user agent
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Get request body (for POST/PUT requests)
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body_bytes = await request.body()
                if body_bytes:
                    body = body_bytes.decode('utf-8')[:1000]  # Limit to 1000 chars
            except Exception:
                body = "Unable to read body"
        
        logger.info(f"API Request: {request.method} {request.url.path}", extra={
            'request_id': request_id,
            'method': request.method,
            'path': request.url.path,
            'query_params': str(request.query_params),
            'client_ip': client_ip,
            'user_agent': user_agent,
            'headers': dict(request.headers),
            'body': body,
            'operation': 'api_request'
        })
    
    async def _log_response(self, request: Request, response: Response, request_id: str, process_time: float):
        """Log response details"""
        
        logger.info(f"API Response: {request.method} {request.url.path} -> {response.status_code}", extra={
            'request_id': request_id,
            'method': request.method,
            'path': request.url.path,
            'status_code': response.status_code,
            'process_time_seconds': process_time,
            'response_headers': dict(response.headers),
            'operation': 'api_response'
        })
    
    async def _log_error(self, request: Request, error: Exception, request_id: str, process_time: float):
        """Log error details"""
        
        logger.error(f"API Error: {request.method} {request.url.path} -> {type(error).__name__}", extra={
            'request_id': request_id,
            'method': request.method,
            'path': request.url.path,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'process_time_seconds': process_time,
            'operation': 'api_error'
        }, exc_info=True)

class PerformanceMiddleware(BaseHTTPMiddleware):
    """Middleware for performance monitoring"""
    
    def __init__(self, app, slow_request_threshold: float = 1.0):
        super().__init__(app)
        self.slow_request_threshold = slow_request_threshold
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        
        # Log slow requests
        if process_time > self.slow_request_threshold:
            logger.warning(f"Slow request detected", extra={
                'request_id': getattr(request.state, 'request_id', 'unknown'),
                'method': request.method,
                'path': request.url.path,
                'process_time_seconds': process_time,
                'threshold_seconds': self.slow_request_threshold,
                'operation': 'slow_request'
            })
        
        # Add performance headers
        response.headers["X-Process-Time"] = str(process_time)
        
        return response

class SecurityMiddleware(BaseHTTPMiddleware):
    """Middleware for security logging"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Log potential security issues
        await self._check_security_issues(request)
        
        response = await call_next(request)
        
        return response
    
    async def _check_security_issues(self, request: Request):
        """Check for potential security issues"""
        
        # Check for suspicious patterns
        suspicious_patterns = [
            '../', '..\\', 'script:', 'javascript:', 'data:',
            'eval(', 'exec(', 'import ', 'os.', 'sys.'
        ]
        
        path = request.url.path.lower()
        query = str(request.query_params).lower()
        
        for pattern in suspicious_patterns:
            if pattern in path or pattern in query:
                logger.warning(f"Potential security issue detected", extra={
                    'request_id': getattr(request.state, 'request_id', 'unknown'),
                    'method': request.method,
                    'path': request.url.path,
                    'query_params': str(request.query_params),
                    'suspicious_pattern': pattern,
                    'client_ip': request.client.host if request.client else 'unknown',
                    'user_agent': request.headers.get("user-agent", "unknown"),
                    'operation': 'security_alert'
                })
                break

