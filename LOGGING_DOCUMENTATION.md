# Comprehensive Logging System Documentation

## Overview
The Madrag RAG system includes a comprehensive logging infrastructure that provides full visibility into system operations, API calls, model initialization, and debugging information.

## Logging Architecture

### 1. Structured Logging
- **JSON Format**: All logs are stored in structured JSON format for easy parsing
- **Colored Console**: Development logs include colored output for better readability
- **Multiple Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Request Tracking**: Each API request gets a unique request ID for tracing

### 2. Log Locations
- **Development**: `logs/madrag.log` (mounted to host)
- **Production**: `/app/logs/madrag.log` (inside container)
- **Console**: Real-time colored output during development

### 3. Log Levels
- **DEBUG**: Detailed information for debugging (development only)
- **INFO**: General information about system operations
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failed operations
- **CRITICAL**: Critical errors that may cause system failure

## Logged Operations

### Core System Operations
- **Model Initialization**: Embedding model loading and initialization
- **Document Loading**: File system operations and document processing
- **Index Creation**: FAISS index creation and management
- **Embedding Generation**: Vector embedding creation
- **Document Retrieval**: Similarity search operations
- **Answer Generation**: LLM API calls and response processing

### API Operations
- **Request Logging**: All incoming API requests with full details
- **Response Logging**: API responses with timing information
- **Error Handling**: Comprehensive error logging with stack traces
- **Performance Monitoring**: Slow request detection and timing
- **Security Monitoring**: Suspicious request pattern detection

### System Operations
- **Startup/Shutdown**: Application lifecycle events
- **Configuration Loading**: Domain and system configuration
- **Health Checks**: System health monitoring
- **Resource Usage**: Memory and performance metrics

## Log Management API

### Get Logs
```bash
GET /logs/
# Parameters:
# - level: Filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
# - operation: Filter by operation type
# - hours: Hours of logs to retrieve (default: 24)
# - limit: Maximum number of logs (default: 100)
```

### Get Log Statistics
```bash
GET /logs/stats
# Returns:
# - Total log count
# - Logs by level
# - Logs by operation
# - Recent errors/warnings count
```

### Get Recent Errors
```bash
GET /logs/errors
# Returns recent error logs only
```

### Clear Logs
```bash
DELETE /logs/
# Clears log files (creates backup first)
```

## Log Entry Structure

```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "logger": "core.embed",
  "message": "Successfully loaded embedding model",
  "module": "embed",
  "function": "get_embedder",
  "line": 18,
  "thread": 12345,
  "process": 67890,
  "request_id": "abc123-def456-ghi789",
  "operation": "model_loaded",
  "model_name": "all-MiniLM-L6-v2",
  "model_type": "SentenceTransformer"
}
```

## Environment Configuration

### Development
```bash
LOG_LEVEL=DEBUG
LOG_FILE=/app/logs/madrag.log
```

### Production
```bash
LOG_LEVEL=INFO
LOG_FILE=/app/logs/madrag.log
```

## Docker Integration

### Volume Mounting
- **Development**: `./logs:/app/logs` - Logs accessible on host
- **Production**: `./logs:/app/logs` - Logs persisted on host

### Environment Variables
- `LOG_LEVEL`: Controls logging verbosity
- `LOG_FILE`: Path to log file
- `ENVIRONMENT`: Development/Production mode

## Monitoring and Alerting

### Performance Monitoring
- **Slow Requests**: Automatically logged when requests exceed threshold
- **Resource Usage**: Memory and CPU usage tracking
- **Error Rates**: Error frequency monitoring

### Security Monitoring
- **Suspicious Patterns**: Detection of potential security issues
- **Request Tracking**: Full request/response logging
- **Access Patterns**: User behavior analysis

## Log Analysis Examples

### Find All Errors in Last 24 Hours
```bash
curl "http://localhost:8000/logs/errors?hours=24"
```

### Get Performance Statistics
```bash
curl "http://localhost:8000/logs/stats?hours=1"
```

### Filter by Operation
```bash
curl "http://localhost:8000/logs/?operation=query_start&limit=50"
```

## Best Practices

### For Developers
1. **Use Structured Logging**: Always include relevant context in log entries
2. **Log at Appropriate Levels**: Use DEBUG for development, INFO for production
3. **Include Request IDs**: Always include request_id for tracing
4. **Log Performance**: Include timing information for critical operations

### For Operations
1. **Monitor Log Files**: Set up log monitoring and alerting
2. **Rotate Logs**: Implement log rotation to prevent disk space issues
3. **Backup Logs**: Regular backup of log files for analysis
4. **Set Up Alerts**: Configure alerts for ERROR and CRITICAL levels

## Troubleshooting

### Common Issues
1. **Missing Logs**: Check LOG_FILE environment variable
2. **Permission Issues**: Ensure logs directory is writable
3. **Disk Space**: Monitor log file sizes and implement rotation
4. **Performance Impact**: Adjust log level in production

### Debug Commands
```bash
# View real-time logs
docker-compose -f docker-compose.dev.yaml logs -f backend

# Check log file
tail -f logs/madrag.log

# Get recent errors via API
curl "http://localhost:8000/logs/errors?hours=1"
```

## Integration with External Tools

### ELK Stack
- Logs are in JSON format, ready for Elasticsearch ingestion
- Use Logstash to parse and forward logs
- Create Kibana dashboards for visualization

### Prometheus/Grafana
- Export log metrics to Prometheus
- Create Grafana dashboards for monitoring
- Set up alerting rules

### Splunk
- Forward logs to Splunk for analysis
- Create dashboards and alerts
- Use Splunk's ML capabilities for anomaly detection

