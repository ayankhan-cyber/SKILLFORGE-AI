@echo off
rem Sets up SkillForge AI on first run, then starts it.
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 echo Install Python 3.12 or newer from python.org first.& goto failed
where npm >nul 2>nul
if errorlevel 1 echo Install Node.js LTS from nodejs.org first.& goto failed
if not exist backend\.venv\Scripts\python.exe py -3 -m venv backend\.venv
if errorlevel 1 goto failed
backend\.venv\Scripts\python.exe -m pip install -q --disable-pip-version-check -r backend\requirements.txt
if errorlevel 1 goto failed
pushd frontend
if not exist node_modules call npm ci
if errorlevel 1 goto failed
call npm run build
if errorlevel 1 goto failed
popd
echo.
echo SkillForge AI is starting. Open http://127.0.0.1:8000  (Ctrl+C stops it)
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
exit /b
:failed
echo Setup did not finish. Read the message above.
pause
exit /b 1
