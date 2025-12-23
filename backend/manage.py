#!/usr/bin/env python3
"""
Django-style management script for Madrag backend
"""
import os
import sys
import subprocess
from pathlib import Path

def main():
    """Main management function"""
    if len(sys.argv) < 2:
        print("Usage: python manage.py <command>")
        print("Available commands:")
        print("  runserver    - Start development server")
        print("  migrate      - Run database migrations")
        print("  shell        - Start Python shell")
        print("  test         - Run tests")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "runserver":
        # Start FastAPI development server
        subprocess.run([
            "python", "-m", "uvicorn", 
            "api.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    elif command == "migrate":
        print("No migrations needed for this FastAPI app")
    elif command == "shell":
        subprocess.run(["python", "-c", "import api.main; print('FastAPI app loaded')"])
    elif command == "test":
        subprocess.run(["python", "-m", "pytest"])
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
