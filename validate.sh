#!/bin/bash

# Validation Script - 驗證腳本
# 用於測試整個系統是否正確設置

set -e

echo "=========================================="
echo "  系統驗證測試"
echo "  System Validation Test"
echo "=========================================="
echo ""

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 測試計數
TESTS_PASSED=0
TESTS_FAILED=0

# 測試函數
test_command() {
    local name=$1
    local command=$2
    
    echo -n "Testing $name... "
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ PASS${NC}"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC}"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

test_http() {
    local name=$1
    local url=$2
    local expected_status=${3:-200}
    
    echo -n "Testing $name... "
    status=$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null || echo "000")
    
    if [ "$status" -eq "$expected_status" ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $status)"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (HTTP $status, expected $expected_status)"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

echo "1️⃣  檢查必要工具 (Checking required tools)"
echo "----------------------------------------"
test_command "Docker" "docker --version"
test_command "Docker Compose" "docker-compose --version"
test_command "curl" "curl --version"
echo ""

echo "2️⃣  檢查文件結構 (Checking file structure)"
echo "----------------------------------------"
test_command "Backend Dockerfile" "test -f backend/Dockerfile"
test_command "Frontend Dockerfile" "test -f frontend/Dockerfile"
test_command "Docker Compose" "test -f docker-compose.yml"
test_command "Backend main.py" "test -f backend/app/main.py"
test_command "Backend database.py" "test -f backend/app/database.py"
test_command "Frontend API client" "test -f frontend/src/lib/supabase.ts"
test_command "Environment file" "test -f .env"
echo ""

echo "3️⃣  檢查 Docker 容器 (Checking Docker containers)"
echo "----------------------------------------"
if docker-compose ps | grep -q "Up"; then
    echo -e "${GREEN}✓ Docker containers are running${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
    
    test_command "MongoDB container" "docker-compose ps | grep mongodb | grep -q Up"
    test_command "Backend container" "docker-compose ps | grep backend | grep -q Up"
    test_command "Frontend container" "docker-compose ps | grep frontend | grep -q Up"
else
    echo -e "${YELLOW}⚠ Docker containers are not running${NC}"
    echo "Please start the services with: ./start.sh"
    TESTS_FAILED=$((TESTS_FAILED + 4))
fi
echo ""

echo "4️⃣  檢查服務端點 (Checking service endpoints)"
echo "----------------------------------------"
if docker-compose ps | grep -q "Up"; then
    # Wait for services to be fully ready
    echo "Waiting for services to be ready..."
    sleep 5
    
    test_http "Backend Health Check" "http://localhost:8000/health"
    test_http "Backend Root" "http://localhost:8000/"
    test_http "Backend API Docs" "http://localhost:8000/api/docs"
    test_http "Frontend" "http://localhost:3000/"
else
    echo -e "${YELLOW}⚠ Skipping endpoint tests (services not running)${NC}"
    TESTS_FAILED=$((TESTS_FAILED + 4))
fi
echo ""

echo "5️⃣  檢查環境配置 (Checking environment configuration)"
echo "----------------------------------------"
if grep -q "your_openai_api_key_here" .env || grep -q "your_api_key_here" .env; then
    echo -e "${YELLOW}⚠ OpenAI API Key not configured (using placeholder)${NC}"
    echo "  Please set OPENAI_API_KEY in .env file"
    TESTS_FAILED=$((TESTS_FAILED + 1))
elif ! grep -E "^OPENAI_API_KEY=sk-[A-Za-z0-9]{32,}" .env > /dev/null; then
    echo -e "${YELLOW}⚠ OpenAI API Key format may be invalid${NC}"
    echo "  API Key should start with 'sk-' and be at least 32 characters"
    TESTS_FAILED=$((TESTS_FAILED + 1))
else
    echo -e "${GREEN}✓ OpenAI API Key configured and format looks valid${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
fi
echo ""

echo "=========================================="
echo "  測試結果 (Test Results)"
echo "=========================================="
echo -e "Tests Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Tests Failed: ${RED}$TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed! System is ready.${NC}"
    exit 0
else
    echo -e "${YELLOW}⚠️  Some tests failed. Please check the output above.${NC}"
    exit 1
fi
