#!/usr/bin/env python3
"""
Backend Application Starter
"""

import sys
import os

# Get the directory containing this script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Add this directory to sys.path
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

print(f"Script directory: {script_dir}")
print(f"Python path includes: {script_dir in sys.path}")

# Now we can import
try:
    from app.main import app
    print("Successfully imported app.main")
except ImportError as e:
    print(f"Import error: {e}")
    # Try importing from current directory
    import main
    app = main.app
    print("Successfully imported and assigned app from main")

if __name__ == "__main__":
    import uvicorn

    if isinstance(app, str):
        # If app is a string, use it directly
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
            reload=False
        )
    else:
        # If app is an object, use its name
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
            reload=False
        )