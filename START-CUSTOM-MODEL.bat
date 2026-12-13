@echo off
cd /d "%~dp0"
where ollama >nul 2>&1 || (echo Install Ollama first. & pause & exit /b 1)
ollama list
set /p MASAD_MODEL=Enter exact installed Ollama model name: 
if not defined MASAD_MODEL exit /b 1
set /p MASAD_REVIEW_MODEL=Reviewer model (Enter for same model): 
if not defined MASAD_REVIEW_MODEL set "MASAD_REVIEW_MODEL=%MASAD_MODEL%"
call START-MASAD.bat
