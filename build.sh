#!/bin/bash
echo "============================================"
echo "  PDF Merger - 打包为可执行文件"
echo "============================================"
echo ""
echo "[1/2] 安装依赖..."
pip install -r requirements.txt pyinstaller
echo ""
echo "[2/2] 打包中..."
pyinstaller --onefile --windowed --name "PDF合并工具" main.py
echo ""
echo "打包完成！文件在 dist/ 目录下"
