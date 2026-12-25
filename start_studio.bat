@echo off
chcp 65001 > nul
title MCP Instagram Studio (FastAPI + React)
cd /d "%~dp0"
if not exist ".venv-web\Scripts\python.exe" (
    echo [ERROR] No se encontro .venv-web. Crea el entorno con: uv venv .venv-web ^&^& uv pip install --python .venv-web\Scripts\python.exe -r web\backend\requirements.txt
    pause
    exit /b 1
)
echo Iniciando MCP Instagram Studio en http://127.0.0.1:8765 ...
start "" http://127.0.0.1:8765
".venv-web\Scripts\python.exe" -m uvicorn web.backend.main:app --host 127.0.0.1 --port 8765
pause
