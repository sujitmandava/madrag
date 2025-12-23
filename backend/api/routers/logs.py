# api/routers/logs.py
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel
import os
import json
from datetime import datetime, timedelta
from core.logging_config import get_logger

router = APIRouter(prefix="/logs", tags=["Logs"])

class LogEntry(BaseModel):
    timestamp: str
    level: str
    logger: str
    message: str
    module: str
    function: str
    line: int
    operation: Optional[str] = None
    request_id: Optional[str] = None
    extra_data: Optional[dict] = None

class LogStats(BaseModel):
    total_logs: int
    logs_by_level: dict
    logs_by_operation: dict
    recent_errors: int
    recent_warnings: int

@router.get("/", response_model=List[LogEntry])
async def get_logs(
    level: Optional[str] = Query(None, description="Filter by log level"),
    operation: Optional[str] = Query(None, description="Filter by operation"),
    hours: int = Query(24, description="Hours of logs to retrieve"),
    limit: int = Query(100, description="Maximum number of logs to return")
):
    """Get recent log entries with optional filtering"""
    
    logger = get_logger(__name__)
    logger.info(f"Retrieving logs", extra={
        'level_filter': level,
        'operation_filter': operation,
        'hours': hours,
        'limit': limit,
        'operation': 'log_retrieval'
    })
    
    try:
        log_file = os.getenv('LOG_FILE', 'logs/madrag.log')
        
        if not os.path.exists(log_file):
            return []
        
        logs = []
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    log_data = json.loads(line.strip())
                    
                    # Parse timestamp
                    log_time = datetime.fromisoformat(log_data['timestamp'].replace('Z', '+00:00'))
                    
                    # Filter by time
                    if log_time < cutoff_time:
                        continue
                    
                    # Filter by level
                    if level and log_data.get('level', '').upper() != level.upper():
                        continue
                    
                    # Filter by operation
                    if operation and log_data.get('operation', '') != operation:
                        continue
                    
                    logs.append(LogEntry(
                        timestamp=log_data['timestamp'],
                        level=log_data['level'],
                        logger=log_data['logger'],
                        message=log_data['message'],
                        module=log_data.get('module', ''),
                        function=log_data.get('function', ''),
                        line=log_data.get('line', 0),
                        operation=log_data.get('operation'),
                        request_id=log_data.get('request_id'),
                        extra_data={k: v for k, v in log_data.items() 
                                  if k not in ['timestamp', 'level', 'logger', 'message', 
                                              'module', 'function', 'line', 'operation', 'request_id']}
                    ))
                    
                    if len(logs) >= limit:
                        break
                        
                except json.JSONDecodeError:
                    continue
        
        # Sort by timestamp (newest first)
        logs.sort(key=lambda x: x.timestamp, reverse=True)
        
        logger.info(f"Retrieved {len(logs)} log entries", extra={
            'log_count': len(logs),
            'operation': 'log_retrieval_complete'
        })
        
        return logs
        
    except Exception as e:
        logger.error(f"Failed to retrieve logs", extra={
            'error': str(e),
            'operation': 'log_retrieval_failed'
        }, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats", response_model=LogStats)
async def get_log_stats(hours: int = Query(24, description="Hours of logs to analyze")):
    """Get log statistics"""
    
    logger = get_logger(__name__)
    logger.info(f"Generating log statistics", extra={
        'hours': hours,
        'operation': 'log_stats_generation'
    })
    
    try:
        log_file = os.getenv('LOG_FILE', 'logs/madrag.log')
        
        if not os.path.exists(log_file):
            return LogStats(
                total_logs=0,
                logs_by_level={},
                logs_by_operation={},
                recent_errors=0,
                recent_warnings=0
            )
        
        stats = {
            'total_logs': 0,
            'logs_by_level': {},
            'logs_by_operation': {},
            'recent_errors': 0,
            'recent_warnings': 0
        }
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    log_data = json.loads(line.strip())
                    
                    # Parse timestamp
                    log_time = datetime.fromisoformat(log_data['timestamp'].replace('Z', '+00:00'))
                    
                    # Filter by time
                    if log_time < cutoff_time:
                        continue
                    
                    stats['total_logs'] += 1
                    
                    # Count by level
                    level = log_data.get('level', 'UNKNOWN')
                    stats['logs_by_level'][level] = stats['logs_by_level'].get(level, 0) + 1
                    
                    # Count by operation
                    operation = log_data.get('operation', 'unknown')
                    stats['logs_by_operation'][operation] = stats['logs_by_operation'].get(operation, 0) + 1
                    
                    # Count errors and warnings
                    if level == 'ERROR':
                        stats['recent_errors'] += 1
                    elif level == 'WARNING':
                        stats['recent_warnings'] += 1
                        
                except json.JSONDecodeError:
                    continue
        
        logger.info(f"Generated log statistics", extra={
            'total_logs': stats['total_logs'],
            'operation': 'log_stats_complete'
        })
        
        return LogStats(**stats)
        
    except Exception as e:
        logger.error(f"Failed to generate log statistics", extra={
            'error': str(e),
            'operation': 'log_stats_failed'
        }, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/errors")
async def get_recent_errors(hours: int = Query(24, description="Hours of errors to retrieve")):
    """Get recent error logs"""
    
    logger = get_logger(__name__)
    logger.info(f"Retrieving recent errors", extra={
        'hours': hours,
        'operation': 'error_retrieval'
    })
    
    try:
        errors = await get_logs(level="ERROR", hours=hours, limit=50)
        
        logger.info(f"Retrieved {len(errors)} error logs", extra={
            'error_count': len(errors),
            'operation': 'error_retrieval_complete'
        })
        
        return errors
        
    except Exception as e:
        logger.error(f"Failed to retrieve errors", extra={
            'error': str(e),
            'operation': 'error_retrieval_failed'
        }, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/")
async def clear_logs():
    """Clear log files (admin only)"""
    
    logger = get_logger(__name__)
    logger.warning(f"Clearing log files", extra={
        'operation': 'log_clear'
    })
    
    try:
        log_file = os.getenv('LOG_FILE', 'logs/madrag.log')
        
        if os.path.exists(log_file):
            # Create backup before clearing
            backup_file = f"{log_file}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            os.rename(log_file, backup_file)
            
            logger.info(f"Log files cleared and backed up", extra={
                'backup_file': backup_file,
                'operation': 'log_clear_complete'
            })
            
            return {"message": "Logs cleared successfully", "backup": backup_file}
        else:
            return {"message": "No log file found"}
            
    except Exception as e:
        logger.error(f"Failed to clear logs", extra={
            'error': str(e),
            'operation': 'log_clear_failed'
        }, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

