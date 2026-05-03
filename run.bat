@echo off
chcp 65001 >nul
pip install -r requirements.txt -q 2>nul
python main.py
