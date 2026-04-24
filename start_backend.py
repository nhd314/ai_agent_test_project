#!/usr/bin/env python3
"""
Backend Application Starter
"""

import sys
import os
import uvicorn

# Add the backend directory to Python path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

if __name__ == "__main__":
    from app.main import app

    print("Starting Agent API Server...")
    print("Access it at: http://127.0.0.1:8000")
    print("API Documentation: http://127.0.0.1:8000/docs")

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )