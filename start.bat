@echo off
setlocal
cd /d "%~dp0"
if not exist "ACE-Step-1.5\.venv\Scripts\python.exe" (echo Run setup.bat first. & pause & exit /b 1)
ACE-Step-1.5\.venv\Scripts\python.exe -X utf8 launcher\launch.py %*
pause
