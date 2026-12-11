@echo off
cd /d "%~dp0"
set AGENT_MODEL=
start "GPU check" cmd /k "timeout /t 45 /nobreak & ollama ps"
python agent.py "grade sum.py. The question was: print the sum of 1 to n."
pause
