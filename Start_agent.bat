@echo off
title AI Orchestrator - System Console
color 0A

echo ==================================================
echo   INITIALIZING AI AGENT SYSTEM...
echo   MODE: LOCALHOST
echo ==================================================
echo.

:: --- Step 1: Start Ollama ---
echo [1/4] Checking AI Engine(Ollama)...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo    - Ollama is already running in background. 
) else (
    echo    - Ollama is OFF. Starting it now...
    start /B ollama server
    timeout /t 5 >nul 
    echo    - Ollama started successfully.
)

:: --- Step 2: Activate Python Environment ---
echo [2/4] Activating Virtual Environment...
call venv\Scripts\activate

:: --- Step 3: Checking Database connection ---
echo [3/4] Checking Database Connection...
if exist "database\agent_memory.db" (
    echo    - Database found.
) else (
    echo    - Database missing! Running setup...
    python setup_db.py
)

:: --- Step 4: Launch UI ---
echo [3/3] Launching Interface...
echo.
echo    - Press Ctrl+C to stop the server.
echo.
streamlit run app.py
pause