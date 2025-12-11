#!/usr/bin/env python3
"""
Utility script for diagnosing and fixing common issues with the Multi-Agent Chat System.
"""

import os
import sys
import json
from pathlib import Path


def check_environment():
    """Check environment configuration."""
    print("=" * 60)
    print("Environment Check")
    print("=" * 60)
    
    issues = []
    
    # Check Python version
    python_version = sys.version_info
    print(f"\n✓ Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    if python_version < (3, 8):
        issues.append("Python 3.8+ required")
    
    # Check .env file
    env_file = Path(".env")
    if env_file.exists():
        print("✓ .env file found")
    else:
        print("⚠️  .env file not found")
        print("   Create one from .env.example: cp .env.example .env")
        issues.append(".env file missing")
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"✓ OPENAI_API_KEY set (length: {len(api_key)})")
    else:
        print("❌ OPENAI_API_KEY not set")
        issues.append("OPENAI_API_KEY not configured")
    
    # Check required directories
    dirs = ["core", "api", "cli"]
    for d in dirs:
        if Path(d).exists():
            print(f"✓ {d}/ directory exists")
        else:
            print(f"❌ {d}/ directory missing")
            issues.append(f"{d}/ directory missing")
    
    return issues


def check_dependencies():
    """Check if all required packages are installed."""
    print("\n" + "=" * 60)
    print("Dependency Check")
    print("=" * 60 + "\n")
    
    issues = []
    
    packages = [
        ("fastapi", "FastAPI framework"),
        ("uvicorn", "ASGI server"),
        ("pydantic", "Data validation"),
        ("langchain", "LangChain framework"),
        ("langchain_openai", "OpenAI integration"),
        ("click", "CLI framework"),
        ("colorama", "Terminal colors"),
        ("python-dotenv", "Environment variables"),
        ("pymongo", "MongoDB driver"),
    ]
    
    for package, description in packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✓ {package:20s} - {description}")
        except ImportError:
            print(f"❌ {package:20s} - {description} (MISSING)")
            issues.append(f"{package} not installed")
    
    return issues


def check_file_structure():
    """Check if all required files exist."""
    print("\n" + "=" * 60)
    print("File Structure Check")
    print("=" * 60 + "\n")
    
    issues = []
    
    files = {
        "Core Module": [
            "core/__init__.py",
            "core/models.py",
            "core/agent.py",
            "core/chat.py",
            "core/constants.py",
        ],
        "API Module": [
            "api/__init__.py",
            "api/main.py",
            "api/models.py",
            "api/services.py",
        ],
        "CLI Module": [
            "cli/chat_cli.py",
        ],
        "Documentation": [
            "README.md",
            "API_DOCUMENTATION.md",
            "ARCHITECTURE.md",
        ],
        "Configuration": [
            "requirements.txt",
            ".env.example",
        ],
    }
    
    for category, file_list in files.items():
        print(f"{category}:")
        for file_path in file_list:
            if Path(file_path).exists():
                print(f"  ✓ {file_path}")
            else:
                print(f"  ❌ {file_path} (MISSING)")
                issues.append(f"{file_path} missing")
        print()
    
    return issues


def check_imports():
    """Test if key imports work."""
    print("=" * 60)
    print("Import Check")
    print("=" * 60 + "\n")
    
    issues = []
    
    imports = [
        ("core", "Core module"),
        ("core.models", "Core models"),
        ("core.agent", "Agent classes"),
        ("core.chat", "Chat management"),
        ("api.services", "API services"),
        ("api.models", "API models"),
    ]
    
    for module, description in imports:
        try:
            __import__(module)
            print(f"✓ {module:20s} - {description}")
        except ImportError as e:
            print(f"❌ {module:20s} - {description} ({e})")
            issues.append(f"Cannot import {module}")
    
    return issues


def test_core_functionality():
    """Test basic core functionality."""
    print("\n" + "=" * 60)
    print("Core Functionality Test")
    print("=" * 60 + "\n")
    
    issues = []
    
    try:
        from core import AgentPersonality, GroupChat, PREDEFINED_PERSONALITIES
        
        # Test personality creation
        personality = AgentPersonality(
            name="Test",
            role="Tester",
            personality_traits="test",
            speaking_style="test",
            background="test"
        )
        print("✓ AgentPersonality creation works")
        
        # Test GroupChat creation
        chat = GroupChat("Test Chat")
        print("✓ GroupChat creation works")
        
        # Test presets
        if len(PREDEFINED_PERSONALITIES) > 0:
            print(f"✓ Presets loaded ({len(PREDEFINED_PERSONALITIES)} available)")
        else:
            print("❌ No presets found")
            issues.append("Presets not loaded")
            
    except Exception as e:
        print(f"❌ Core functionality test failed: {e}")
        issues.append(f"Core functionality error: {e}")
    
    return issues


def test_api_services():
    """Test API service layer."""
    print("\n" + "=" * 60)
    print("API Services Test")
    print("=" * 60 + "\n")
    
    issues = []
    
    try:
        from api.services import ChatSessionManager, AgentService, ChatService
        
        # Test session manager
        manager = ChatSessionManager()
        session = manager.create_session("Test", "en")
        print("✓ Session creation works")
        
        # Test agent service
        agent_service = AgentService(manager)
        print("✓ Agent service initialization works")
        
        # Test chat service
        chat_service = ChatService(manager)
        message = chat_service.send_message(session.session_id, "User", "Test")
        print("✓ Chat service works")
        
    except Exception as e:
        print(f"❌ API services test failed: {e}")
        issues.append(f"API services error: {e}")
    
    return issues


def generate_report(all_issues):
    """Generate a summary report."""
    print("\n" + "=" * 60)
    print("Diagnostic Report")
    print("=" * 60 + "\n")
    
    if not all_issues:
        print("✅ No issues found! System is ready to use.")
        print("\nNext steps:")
        print("  1. Start the API: python run_api.py --dev")
        print("  2. Start the CLI: python cli/chat_cli.py")
        print("  3. View API docs: http://localhost:8000/docs")
    else:
        print(f"❌ Found {len(all_issues)} issue(s):\n")
        for i, issue in enumerate(all_issues, 1):
            print(f"  {i}. {issue}")
        
        print("\n💡 Suggested fixes:")
        
        if any("not installed" in issue for issue in all_issues):
            print("  • Install dependencies: pip install -r requirements.txt")
        
        if any("API_KEY" in issue for issue in all_issues):
            print("  • Set OPENAI_API_KEY in .env file")
        
        if any("missing" in issue for issue in all_issues):
            print("  • Ensure you're in the correct directory")
            print("  • Check if files were properly cloned from repository")


def main():
    """Run all diagnostic checks."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  Multi-Agent Chat System - Diagnostic Tool                ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print("\n")
    
    all_issues = []
    
    # Run all checks
    all_issues.extend(check_environment())
    all_issues.extend(check_dependencies())
    all_issues.extend(check_file_structure())
    all_issues.extend(check_imports())
    all_issues.extend(test_core_functionality())
    all_issues.extend(test_api_services())
    
    # Generate report
    generate_report(all_issues)
    
    print("\n")
    
    return 0 if not all_issues else 1


if __name__ == "__main__":
    sys.exit(main())
