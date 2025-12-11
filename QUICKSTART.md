# Quick Start Guide

## Overview

Multi-Agent Chat System with modular architecture:
- **Core Module**: Reusable business logic
- **API Module**: RESTful API interface  
- **CLI Module**: Command-line interface

## Installation

```bash
# 1. Clone and install
git clone <repository-url>
cd hackthon
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

## Quick Start

### REST API (Recommended)

```bash
python run_api.py --dev
```

Visit: http://localhost:8000/docs

### CLI

```bash
python cli/chat_cli.py --language zh --auto
```

## Verify Installation

```bash
python diagnose.py
```

## Documentation

- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - Complete API reference
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- [README.md](README.md) - Full user guide
