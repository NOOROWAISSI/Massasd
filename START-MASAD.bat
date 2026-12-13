@echo off
cd /d "%~dp0"
where py >nul 2>&1 || (echo Install Python first. & pause & exit /b 1)
where ollama >nul 2>&1 || (echo Install Ollama first. & pause & exit /b 1)
if not defined OLLAMA_NUM_PARALLEL set OLLAMA_NUM_PARALLEL=1
if not defined OLLAMA_MAX_QUEUE set OLLAMA_MAX_QUEUE=8
ollama list >nul 2>&1 || (start "Ollama" ollama serve & timeout /t 5 /nobreak >nul)
if not defined MASAD_MODEL set MASAD_MODEL=gemma3:4b
start "MASAD V52 Server - 8770" cmd /k py -3 server.py
timeout /t 3 /nobreak >nul
start http://127.0.0.1:8770/?view=chef^&build=52
