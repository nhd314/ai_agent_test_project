#!/usr/bin/env python3
"""
Backend Application Entry Point
"""

import sys
import os

# Add the backend directory to the Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    import uvicorn

    # Set the app module
    app_module = "app.main:app"

    uvicorn.run(
        app_module,
        host="127.0.0.1",
        port=8000,
        reload=True
    )