@echo off
echo Starting CyberSec Study Tool...
python main.py
if errorlevel 1 (
    echo.
    echo Python not found. Please install Python from https://python.org
    pause
)
