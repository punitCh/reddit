@echo off
TITLE TurboStream AI Launcher

:: 1. Navigate to the exact folder
cd /d "%~dp0"

:: 2. Start Ollama in its OWN separate, minimized window
start /MIN "Ollama Engine" ollama serve

:: 3. Start Python in its OWN separate, minimized window
start /MIN "TurboStream Backend" python server.py

:: 4. Close this main launcher window automatically!
exit