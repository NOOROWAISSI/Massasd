@echo off
cd /d "%~dp0"
where py >nul 2>&1 || (echo Install Python first. & pause & exit /b 1)
where ollama >nul 2>&1 || (echo Install Ollama first. & pause & exit /b 1)
py -3 -c "import qrcode, PIL" >nul 2>&1 || py -3 -m pip install "qrcode[pil]"
ollama list >nul 2>&1 || (start "Ollama" ollama serve & timeout /t 5 /nobreak >nul)
if not defined MASAD_MODEL set "MASAD_MODEL=gemma3:4b"
if not defined MASSAD_PORT set "MASSAD_PORT=3090"
start "MASSAD Integrated" cmd /k py -3 integrated_server.py
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:%MASSAD_PORT%/"
