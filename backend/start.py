#!/usr/bin/env python3
"""
Startup script for Truth Herald Fact-Checking Backend
"""
import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python version: {sys.version}")

def check_environment_variables():
    """Check if required environment variables are set"""
    required_vars = ['GOOGLE_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("Error: Missing required environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\nPlease set these variables in your .env file or environment")
        print("Example .env file:")
        print("GOOGLE_API_KEY=your_google_api_key_here")
        sys.exit(1)
    
    print("✓ Environment variables configured")

def install_dependencies():
    """Install Python dependencies"""
    print("Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if not env_file.exists():
        print("Creating .env file...")
        env_content = """# Google Generative AI API Key
GOOGLE_API_KEY=your_google_api_key_here

# Database Configuration
DATABASE_URL=sqlite:///./factcheck.db

# RSS Feed Configuration
RSS_FEEDS_UPDATE_INTERVAL=3600

# LLM Configuration
LLM_MODEL=gemini-pro
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=2048

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
"""
        with open(env_file, "w") as f:
            f.write(env_content)
        print("✓ Created .env file")
        print("Please edit .env file and add your Google API key")
        return False
    return True

def start_server():
    """Start the FastAPI server"""
    print("Starting Truth Herald Fact-Checking API...")
    print("API will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

def main():
    """Main startup function"""
    print("=" * 60)
    print("Truth Herald Fact-Checking Backend")
    print("=" * 60)
    
    # Check Python version
    check_python_version()
    
    # Create .env file if needed
    env_ready = create_env_file()
    
    if not env_ready:
        print("\nPlease edit the .env file with your Google API key and run again.")
        return
    
    # Reload environment variables after creating .env file
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check environment variables
    check_environment_variables()
    
    # Install dependencies
    install_dependencies()
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
