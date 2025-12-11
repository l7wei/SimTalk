#!/bin/bash

# 清理舊目錄和檔案的腳本
# 執行此腳本會移除重構前的舊檔案和目錄

echo "================================"
echo "SimTalk 專案清理腳本"
echo "================================"
echo ""
echo "此腳本將刪除以下舊的檔案和目錄："
echo "  - api/ (已整合到 backend/)"
echo "  - core/ (已整合到 backend/)"
echo "  - cli/ (已整合到 backend/，可選保留)"
echo "  - mongo_api/ (已整合到 backend/)"
echo "  - simtalk-main/ (已移至 frontend/)"
echo "  - requirements.txt (已移至 backend/)"
echo "  - README_OLD.md"
echo ""
echo "⚠️  警告：此操作不可逆！"
echo ""

read -p "確定要繼續嗎？(yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "取消清理"
    exit 0
fi

echo ""
echo "開始清理..."

# 刪除舊目錄
if [ -d "api" ] && [ -d "backend/api" ]; then
    echo "刪除 api/"
    rm -rf api
fi

if [ -d "core" ] && [ -d "backend/core" ]; then
    echo "刪除 core/"
    rm -rf core
fi

if [ -d "mongo_api" ]; then
    echo "刪除 mongo_api/"
    rm -rf mongo_api
fi

if [ -d "simtalk-main" ] && [ -d "frontend" ]; then
    echo "刪除 simtalk-main/"
    rm -rf simtalk-main
fi

# CLI 可選刪除
read -p "是否刪除 cli/ 目錄？(yes/no): " delete_cli
if [ "$delete_cli" = "yes" ] && [ -d "cli" ]; then
    echo "刪除 cli/"
    rm -rf cli
fi

# 刪除舊檔案
if [ -f "requirements.txt" ] && [ -f "backend/requirements.txt" ]; then
    echo "刪除根目錄的 requirements.txt"
    rm requirements.txt
fi

if [ -f "README_OLD.md" ]; then
    echo "刪除 README_OLD.md"
    rm README_OLD.md
fi

# 刪除舊的文檔（如果已經有新版本）
OLD_DOCS=(
    "API_DOCUMENTATION.md"
    "ARCHITECTURE.md"
    "IMPLEMENTATION.md"
    "MIGRATION.md"
    "QUICKSTART.md"
)

for doc in "${OLD_DOCS[@]}"; do
    if [ -f "$doc" ]; then
        read -p "是否刪除 $doc？(yes/no): " delete_doc
        if [ "$delete_doc" = "yes" ]; then
            echo "刪除 $doc"
            rm "$doc"
        fi
    fi
done

echo ""
echo "清理完成！"
echo ""
echo "保留的目錄："
echo "  - backend/"
echo "  - frontend/"
if [ -d "cli" ]; then
    echo "  - cli/ (你選擇保留)"
fi
echo ""
echo "現在的專案結構已經更加清晰簡潔！"
echo ""
echo "下一步："
echo "1. 執行 git status 查看變更"
echo "2. 執行 git add . 添加變更"
echo "3. 執行 git commit -m 'Clean up old directories'"
