#!/usr/bin/env python3
"""
Neon Chatbot Web Interface Launcher
Starts both the FastAPI backend and React frontend servers
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

def run_command(command, cwd=None, shell=True):
    """Run a command in a subprocess"""
    try:
        if shell:
            process = subprocess.Popen(command, shell=True, cwd=cwd)
        else:
            process = subprocess.Popen(command, cwd=cwd)
        return process
    except Exception as e:
        print(f"Error running command '{command}': {e}")
        return None

def main():
    print("🚀 Starting Neon Chatbot Web Interface...")
    print("=" * 50)

    # Get the current directory
    current_dir = Path(__file__).parent.absolute()

    # Check if required files exist
    api_file = current_dir / "backend" / "core" / "api.py"

    # Also check for simple API as fallback
    simple_api_file = current_dir / "simple_api.py"
    frontend_dir = current_dir / "frontend"
    package_json = frontend_dir / "package.json"

    if not api_file.exists():
        print("❌ Error: api.py not found!")
        sys.exit(1)

    if not frontend_dir.exists() or not package_json.exists():
        print("❌ Error: Frontend directory or package.json not found!")
        sys.exit(1)

    print("📦 Installing frontend dependencies...")
    npm_install = run_command("npm install", cwd=str(frontend_dir))

    if npm_install:
        npm_install.wait()
        if npm_install.returncode != 0:
            print("❌ Error: Failed to install frontend dependencies!")
            sys.exit(1)

    print("✅ Dependencies installed successfully!")

    # Kill any existing processes on port 3000
    print("\n🔧 Checking for existing processes on port 3000...")
    kill_port = run_command("for /f \"tokens=5\" %a in ('netstat -aon ^| find \":3000\" ^| find \"LISTENING\"') do taskkill /f /pid %a", shell=True)
    if kill_port:
        kill_port.wait()
        time.sleep(2)  # Wait for port to be freed

    # Start the backend server with proper PYTHONPATH
    print("\n🔧 Starting FastAPI backend server...")
    backend_process = run_command(f'set PYTHONPATH="{current_dir}" && python "{api_file}"', shell=True)

    if not backend_process:
        print("❌ Error: Failed to start backend server!")
        sys.exit(1)

    # Wait a moment for backend to start
    time.sleep(3)

    # Start the frontend server
    print("🎨 Starting React frontend server...")
    frontend_process = run_command("npm start", cwd=str(frontend_dir))

    if not frontend_process:
        print("❌ Error: Failed to start frontend server!")
        backend_process.terminate()
        sys.exit(1)

    print("\n" + "=" * 50)
    print("🎉 Both servers are running!")
    print("📡 Backend API: http://localhost:8000")
    print("🌐 Frontend:    http://localhost:3000")
    print("📖 API Docs:   http://localhost:8000/docs")
    print("=" * 50)
    print("\nPress Ctrl+C to stop both servers...")

    def signal_handler(signum, frame):
        print("\n\n🛑 Shutting down servers...")
        if backend_process:
            backend_process.terminate()
        if frontend_process:
            frontend_process.terminate()
        print("✅ Servers stopped. Goodbye!")
        sys.exit(0)

    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        # Wait for both processes
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        signal_handler(signal.SIGINT, None)

if __name__ == "__main__":
    main()
