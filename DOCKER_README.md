# Madrag RAG System - Docker Setup

This project has been restructured with separate Docker configurations for development and production environments.

## Project Structure

```
madrag/
├── backend/                 # Backend application
│   ├── api/                # FastAPI application
│   ├── core/               # Core modules
│   ├── domains/             # Domain configurations
│   ├── manage.py           # Django-style management script
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile.dev      # Development Dockerfile
│   └── Dockerfile.prod     # Production Dockerfile
├── ui/                     # Frontend application
│   ├── src/               # React source code
│   ├── Dockerfile.dev     # Development Dockerfile
│   ├── Dockerfile.prod    # Production Dockerfile
│   └── nginx.conf         # Nginx configuration
├── docker-compose.dev.yaml  # Development environment
└── docker-compose.prod.yaml # Production environment
```

## Quick Start

### Development Environment
```bash
# Start development services (Python manage.py runserver + npm dev)
docker-compose -f docker-compose.dev.yaml up --build

# Access:
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Production Environment
```bash
# Start production services (uvicorn + nginx)
docker-compose -f docker-compose.prod.yaml up --build

# Access:
# Application: http://localhost (nginx serves frontend + proxies API)
# Backend API: http://localhost/api (proxied through nginx)
```

## Development vs Production

### Development
- **Backend**: `python manage.py runserver` with hot reload
- **Frontend**: `npm run dev` with hot reload
- **Volumes**: Source code mounted for live updates
- **Debugging**: Full development tools included

### Production
- **Backend**: `uvicorn` with multiple workers
- **Frontend**: Built React app served by nginx
- **Optimized**: Minimal dependencies, security hardened
- **Performance**: Gzip compression, caching, health checks

## Commands

```bash
# Development
docker-compose -f docker-compose.dev.yaml up --build
docker-compose -f docker-compose.dev.yaml down

# Production
docker-compose -f docker-compose.prod.yaml up --build
docker-compose -f docker-compose.prod.yaml down

# View logs
docker-compose -f docker-compose.dev.yaml logs -f
docker-compose -f docker-compose.prod.yaml logs -f
```

## Backend Management

The backend includes a Django-style `manage.py` script:

```bash
# Inside backend container
python manage.py runserver    # Start development server
python manage.py migrate      # Run migrations (if any)
python manage.py shell        # Start Python shell
python manage.py test         # Run tests
```

## Environment Variables

- **Development**: Hot reload enabled, debug mode
- **Production**: Optimized builds, security headers, rate limiting
