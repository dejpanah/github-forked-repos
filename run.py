#!/usr/bin/env python3
"""
Quick startup script for GitHub Forked Repos Viewer
"""
import os
import sys
import subprocess
from pathlib import Path

def main():
    project_root = Path(__file__).parent
    backend_dir = project_root / "backend"
    env_file = backend_dir / ".env"
    env_example = backend_dir / ".env.example"
    
    # Check if .env exists
    if not env_file.exists():
        if env_example.exists():
            print("⚠️  No .env file found. Creating from template...")
            env_file.write_text(env_example.read_text())
        else:
            print("❌ No .env.example found!")
            sys.exit(1)
        
        print(f"📝 Please edit {env_file} and add your GITHUB_TOKEN")
        print("   Get a token at: https://github.com/settings/tokens")
        sys.exit(1)
    
    # Check if token is set
    env_content = env_file.read_text()
    if "GITHUB_TOKEN=your_github_pat_here" in env_content or "GITHUB_TOKEN=" not in env_content:
        print("❌ GITHUB_TOKEN not configured in .env")
        print(f"   Edit {env_file} and add your token")
        sys.exit(1)
    
    # Check dependencies
    requirements = backend_dir / "requirements.txt"
    if requirements.exists():
        print("📦 Installing/updating dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements)], check=True)
    
    # Run the server
    print("🚀 Starting server at http://localhost:8000")
    print("   Press Ctrl+C to stop\n")
    
    os.chdir(backend_dir)
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")

if __name__ == "__main__":
    main()