#!/bin/bash

# SimTalk Quick Setup Script
# This script helps you quickly set up and run SimTalk

set -e

echo "================================"
echo "SimTalk Quick Setup"
echo "================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your OpenAI API Key"
    echo "   Run: nano .env  (or use your preferred editor)"
    echo ""
    read -p "Press Enter after you've added your API key to continue..."
fi

# Validate OpenAI API Key
source .env
if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_api_key_here" ]; then
    echo "❌ OpenAI API Key not set in .env file"
    echo "   Please edit .env and add a valid OPENAI_API_KEY"
    exit 1
fi

echo "✅ Environment variables configured"
echo ""

# Build and start services
echo "🏗️  Building Docker images (this may take a few minutes)..."
docker-compose build

echo ""
echo "🚀 Starting services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🏥 Checking service health..."

# Check MongoDB
if docker-compose ps mongodb | grep -q "Up"; then
    echo "✅ MongoDB is running"
else
    echo "❌ MongoDB failed to start"
    docker-compose logs mongodb
fi

# Check Backend
if docker-compose ps backend | grep -q "Up"; then
    echo "✅ Backend is running"
else
    echo "❌ Backend failed to start"
    docker-compose logs backend
fi

# Check Frontend
if docker-compose ps frontend | grep -q "Up"; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend failed to start"
    docker-compose logs frontend
fi

echo ""
echo "================================"
echo "✨ SimTalk is ready!"
echo "================================"
echo ""
echo "📱 Frontend:    http://localhost:3000"
echo "📚 API Docs:    http://localhost:8000/docs"
echo "🗄️  MongoDB:     localhost:27017"
echo ""
echo "Useful commands:"
echo "  docker-compose logs -f           # View all logs"
echo "  docker-compose logs -f backend   # View backend logs"
echo "  docker-compose logs -f frontend  # View frontend logs"
echo "  docker-compose down              # Stop all services"
echo "  docker-compose down -v           # Stop and remove data"
echo ""
echo "Happy chatting! 🎉"
