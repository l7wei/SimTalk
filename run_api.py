#!/usr/bin/env python3
"""
Startup script for the Multi-Agent Chat API.
Provides easy server startup with various options.
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def check_requirements():
    """Check if all required dependencies are installed."""
    try:
        import fastapi
        import uvicorn
        import pydantic
        from langchain_openai import ChatOpenAI
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\nPlease install required packages:")
        print("  pip install -r requirements.txt")
        return False


def check_api_key():
    """Check if OpenAI API key is configured."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  Warning: OPENAI_API_KEY not found in environment")
        print("   The API will start but agent responses will fail without an API key.")
        print("   Set your API key in .env file or as environment variable.")
        return False
    return True


def start_server(host="0.0.0.0", port=8000, reload=False, workers=1):
    """Start the FastAPI server."""
    import uvicorn
    
    print("\n" + "=" * 60)
    print("🚀 Starting Multi-Agent Chat API Server")
    print("=" * 60)
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Reload: {reload}")
    print(f"Workers: {workers}")
    print("=" * 60)
    print()
    print("📚 Documentation:")
    print(f"   Swagger UI: http://{host}:{port}/docs")
    print(f"   ReDoc: http://{host}:{port}/redoc")
    print(f"   OpenAPI JSON: http://{host}:{port}/openapi.json")
    print()
    print("🔗 Quick Links:")
    print(f"   Health Check: http://{host}:{port}/health")
    print(f"   Presets: http://{host}:{port}/presets")
    print(f"   Sessions: http://{host}:{port}/sessions")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    try:
        uvicorn.run(
            "api.main:app",
            host=host,
            port=port,
            reload=reload,
            workers=workers if not reload else 1,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent Chat API Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Development mode with auto-reload
  python run_api.py --dev
  
  # Production mode with multiple workers
  python run_api.py --port 8080 --workers 4
  
  # Custom host and port
  python run_api.py --host 127.0.0.1 --port 5000
  
Environment Variables:
  OPENAI_API_KEY    OpenAI API key (required for agent responses)
  MODEL_NAME        Default LLM model (default: gpt-3.5-turbo)
        """
    )
    
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind to (default: 8000)"
    )
    
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )
    
    parser.add_argument(
        "--dev",
        action="store_true",
        help="Development mode (equivalent to --reload)"
    )
    
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of worker processes (default: 1, ignored with --reload)"
    )
    
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check requirements and exit"
    )
    
    args = parser.parse_args()
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check API key (warning only)
    has_api_key = check_api_key()
    
    if args.check:
        if has_api_key:
            print("✅ All requirements met!")
        else:
            print("⚠️  Requirements met but API key missing")
        sys.exit(0)
    
    # Combine dev flag with reload
    reload = args.reload or args.dev
    
    # Start server
    start_server(
        host=args.host,
        port=args.port,
        reload=reload,
        workers=args.workers
    )


if __name__ == "__main__":
    main()
