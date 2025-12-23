# api/routers/admin.py
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from pydantic import BaseModel
import os
import yaml
import shutil
from datetime import datetime

router = APIRouter(prefix="/admin", tags=["Admin"])

class DomainCreate(BaseModel):
    name: str
    config: Dict[str, Any]

class DomainUpdate(BaseModel):
    config: Dict[str, Any]

class SystemStatus(BaseModel):
    status: str
    uptime: str
    domains_count: int
    total_documents: int
    system_info: Dict[str, Any]

@router.get("/status", response_model=SystemStatus)
async def get_system_status():
    """Get system status and health information"""
    domains_count = 0
    total_documents = 0
    
    if os.path.exists("domains"):
        for domain in os.listdir("domains"):
            domain_path = os.path.join("domains", domain)
            if os.path.isdir(domain_path):
                domains_count += 1
                
                config_path = os.path.join(domain_path, "config.yaml")
                if os.path.exists(config_path):
                    with open(config_path, 'r') as f:
                        config = yaml.safe_load(f)
                    
                    if 'data_path' in config and os.path.exists(config['data_path']):
                        total_documents += len(os.listdir(config['data_path']))
    
    return SystemStatus(
        status="operational",
        uptime="unknown",  # You can implement actual uptime tracking
        domains_count=domains_count,
        total_documents=total_documents,
        system_info={
            "python_version": "3.11",
            "fastapi_version": "0.104.1",
            "timestamp": datetime.now().isoformat()
        }
    )

@router.post("/domains")
async def create_domain(domain: DomainCreate):
    """Create a new domain"""
    domain_path = f"domains/{domain.name}"
    
    if os.path.exists(domain_path):
        raise HTTPException(status_code=400, detail="Domain already exists")
    
    # Create domain directory
    os.makedirs(domain_path, exist_ok=True)
    
    # Create config file
    config_path = os.path.join(domain_path, "config.yaml")
    with open(config_path, 'w') as f:
        yaml.dump(domain.config, f)
    
    # Create data directory if specified
    if 'data_path' in domain.config:
        os.makedirs(domain.config['data_path'], exist_ok=True)
    
    return {"message": f"Domain '{domain.name}' created successfully"}

@router.put("/domains/{domain_name}")
async def update_domain(domain_name: str, domain_update: DomainUpdate):
    """Update domain configuration"""
    config_path = f"domains/{domain_name}/config.yaml"
    
    if not os.path.exists(config_path):
        raise HTTPException(status_code=404, detail="Domain not found")
    
    with open(config_path, 'w') as f:
        yaml.dump(domain_update.config, f)
    
    return {"message": f"Domain '{domain_name}' updated successfully"}

@router.delete("/domains/{domain_name}")
async def delete_domain(domain_name: str):
    """Delete a domain"""
    domain_path = f"domains/{domain_name}"
    
    if not os.path.exists(domain_path):
        raise HTTPException(status_code=404, detail="Domain not found")
    
    shutil.rmtree(domain_path)
    return {"message": f"Domain '{domain_name}' deleted successfully"}

@router.get("/logs")
async def get_system_logs(limit: int = 100):
    """Get system logs (placeholder)"""
    # This is a placeholder - implement actual logging
    return {
        "message": "Logging not implemented yet",
        "suggestion": "Use Python logging module or external logging service"
    }

@router.post("/backup")
async def create_backup():
    """Create a system backup"""
    backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_path = f"backups/{backup_name}"
    
    os.makedirs("backups", exist_ok=True)
    os.makedirs(backup_path, exist_ok=True)
    
    # Copy domains directory
    if os.path.exists("domains"):
        shutil.copytree("domains", os.path.join(backup_path, "domains"))
    
    return {"message": f"Backup created: {backup_name}"}
