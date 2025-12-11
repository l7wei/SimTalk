#!/usr/bin/env python3
"""
專案結構驗證腳本
檢查所有必要的檔案和目錄是否存在
"""

import os
import sys
from pathlib import Path

# 必須存在的檔案和目錄
REQUIRED_STRUCTURE = {
    "backend": {
        "type": "dir",
        "files": [
            "main.py",
            "database.py", 
            "models.py",
            "requirements.txt",
            "Dockerfile"
        ],
        "dirs": [
            "core",
            "api"
        ]
    },
    "frontend": {
        "type": "dir",
        "files": [
            "package.json",
            "Dockerfile",
            "nginx.conf",
            ".env.example"
        ],
        "dirs": [
            "src"
        ]
    },
    "files": [
        "docker-compose.yml",
        ".env.example",
        "README_NEW.md",
        "DEVELOPMENT.md",
        "MIGRATION_GUIDE.md",
        "setup.sh"
    ]
}

def check_file(path):
    """檢查檔案是否存在"""
    if os.path.isfile(path):
        return True, f"✓ {path}"
    else:
        return False, f"✗ {path} (缺少)"

def check_dir(path):
    """檢查目錄是否存在"""
    if os.path.isdir(path):
        return True, f"✓ {path}/"
    else:
        return False, f"✗ {path}/ (缺少)"

def main():
    """主驗證函數"""
    print("=" * 60)
    print("專案結構驗證")
    print("=" * 60)
    print()
    
    root = Path.cwd()
    all_passed = True
    
    # 檢查後端
    print("📦 後端 (Backend)")
    print("-" * 60)
    backend_dir = root / "backend"
    passed, msg = check_dir(backend_dir)
    print(msg)
    all_passed = all_passed and passed
    
    if passed:
        # 檢查後端檔案
        for file in REQUIRED_STRUCTURE["backend"]["files"]:
            passed, msg = check_file(backend_dir / file)
            print(f"  {msg}")
            all_passed = all_passed and passed
        
        # 檢查後端目錄
        for dir in REQUIRED_STRUCTURE["backend"]["dirs"]:
            passed, msg = check_dir(backend_dir / dir)
            print(f"  {msg}")
            all_passed = all_passed and passed
    
    print()
    
    # 檢查前端
    print("🎨 前端 (Frontend)")
    print("-" * 60)
    frontend_dir = root / "frontend"
    passed, msg = check_dir(frontend_dir)
    print(msg)
    all_passed = all_passed and passed
    
    if passed:
        # 檢查前端檔案
        for file in REQUIRED_STRUCTURE["frontend"]["files"]:
            passed, msg = check_file(frontend_dir / file)
            print(f"  {msg}")
            all_passed = all_passed and passed
        
        # 檢查前端目錄
        for dir in REQUIRED_STRUCTURE["frontend"]["dirs"]:
            passed, msg = check_dir(frontend_dir / dir)
            print(f"  {msg}")
            all_passed = all_passed and passed
        
        # Check lib/api-client.ts (the API client that replaced Supabase)
        api_client_file = frontend_dir / "src" / "lib" / "supabase.ts"
        passed, msg = check_file(api_client_file)
        print(f"  {msg}")
        all_passed = all_passed and passed
    
    print()
    
    # 檢查根目錄檔案
    print("📄 根目錄檔案")
    print("-" * 60)
    for file in REQUIRED_STRUCTURE["files"]:
        passed, msg = check_file(root / file)
        print(msg)
        all_passed = all_passed and passed
    
    print()
    print("=" * 60)
    
    if all_passed:
        print("✅ 所有必要的檔案和目錄都存在！")
        print()
        print("下一步：")
        print("1. 確保 .env 檔案已設定 OPENAI_API_KEY")
        print("2. 執行 ./setup.sh 啟動專案")
        print("3. 訪問 http://localhost:3000")
        return 0
    else:
        print("❌ 有些檔案或目錄缺少")
        print()
        print("請確保：")
        print("1. 已完成專案重構")
        print("2. 所有必要的檔案都已創建")
        print("3. 查看 MIGRATION_GUIDE.md 獲取幫助")
        return 1

if __name__ == "__main__":
    sys.exit(main())
