#!/bin/bash

# Multi-Agent Chat - 快速啟動腳本
# Quick Start Script

set -e

echo "=========================================="
echo "  Multi-Agent Chat - 黑客松演示版本"
echo "  Hackathon Demo Version"
echo "=========================================="
echo ""

# 檢查 Docker
echo "🔍 檢查 Docker..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安裝，請先安裝 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安裝，請先安裝 Docker Compose"
    exit 1
fi

echo "✅ Docker 已安裝"
echo ""

# 檢查 .env 文件
echo "🔍 檢查環境配置..."
if [ ! -f ".env" ]; then
    echo "❌ .env 文件不存在"
    echo "📝 正在創建 .env 文件..."
    cp .env.example .env 2>/dev/null || echo "請手動創建 .env 文件並設置 OPENAI_API_KEY"
fi

# 檢查 OpenAI API Key
if grep -q "your_openai_api_key_here" .env || grep -q "your_api_key_here" .env; then
    echo "⚠️  警告: .env 文件中使用的是佔位符 API Key"
    echo "   請編輯 .env 文件並設置 OPENAI_API_KEY=your_actual_key"
    read -p "按 Enter 繼續，或 Ctrl+C 取消..."
elif ! grep -E "^OPENAI_API_KEY=sk-[A-Za-z0-9]{32,}" .env > /dev/null; then
    echo "⚠️  警告: OpenAI API Key 格式可能無效"
    echo "   API Key 應該以 'sk-' 開頭，並且至少 32 個字符"
    read -p "按 Enter 繼續，或 Ctrl+C 取消..."
fi

echo "✅ 環境配置檢查完成"
echo ""

# 停止舊的容器
echo "🛑 停止舊的容器..."
docker-compose down 2>/dev/null || true
echo ""

# 構建和啟動服務
echo "🏗️  構建並啟動服務..."
echo "   這可能需要幾分鐘時間..."
docker-compose up --build -d

echo ""
echo "⏳ 等待服務啟動..."
sleep 10

# 檢查服務狀態
echo ""
echo "🔍 檢查服務狀態..."
docker-compose ps

echo ""
echo "=========================================="
echo "  ✅ 部署完成！"
echo "=========================================="
echo ""
echo "📱 訪問地址:"
echo "   前端界面: http://localhost:3000"
echo "   後端 API: http://localhost:8000/api/docs"
echo "   健康檢查: http://localhost:8000/health"
echo ""
echo "📊 查看日誌:"
echo "   所有服務: docker-compose logs -f"
echo "   後端:     docker-compose logs -f backend"
echo "   前端:     docker-compose logs -f frontend"
echo "   數據庫:   docker-compose logs -f mongodb"
echo ""
echo "🛑 停止服務:"
echo "   docker-compose down"
echo ""
echo "=========================================="
