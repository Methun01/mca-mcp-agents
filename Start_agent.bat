@echo off
title AI Orchestrator - System Console
color 0A
echo ==================================================
echo   INITIALIZING AI AGENT SYSTEM...
echo   MODE: LOCALHOST
echo ==================================================
echo.
echo [1/3] Activating Virtual Environment...
call venv\Scripts\activate

echo [2/3] Checking Database Connection...
if exist "database\agent_memory.db" (
    echo    - Database found.
) else (
    echo    - Database missing! Running setup...
    python setup_db.py
)

echo [3/3] Launching Interface...
echo.
echo    - Press Ctrl+C to stop the server.
echo.
streamlit run app.py
pause