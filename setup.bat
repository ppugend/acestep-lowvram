@echo off
setlocal
cd /d "%~dp0"
where git >nul 2>nul || (echo Git is missing. Install it with:  winget install Git.Git & goto fail)
where uv >nul 2>nul || (echo uv is missing. Install it with:  winget install astral-sh.uv   then open a new window. & goto fail)
set "VER="
for /f "delims=" %%v in ('uv run -q --no-project python launcher\resolve_version.py') do set "VER=%%v"
if not defined VER goto fail
echo Getting ACE-Step %VER%
if not exist "ACE-Step-1.5\.git" git init -q ACE-Step-1.5 || goto fail
git -C ACE-Step-1.5 fetch -q --depth 1 https://github.com/ACE-Music/ACE-Step-1.5.git %VER% || goto fail
rem Replace ACE-Step's own files even if they were edited. Models, songs and settings stay.
git -C ACE-Step-1.5 -c advice.detachedHead=false checkout -q -f FETCH_HEAD || goto fail
git -C ACE-Step-1.5 clean -fdq -- acestep || goto fail
echo Installing libraries (about 7 GB the first time)
pushd ACE-Step-1.5
uv sync || (popd & goto fail)
popd
ACE-Step-1.5\.venv\Scripts\python.exe -X utf8 launcher\check.py || goto fail
echo.
echo Setup finished. Run start.bat. The first start also downloads the models (about 10 GB).
if defined NOPAUSE exit /b 0
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File launcher\shortcut.ps1 -Check
if errorlevel 1 goto done
choice /c YN /m "Create a desktop shortcut for start.bat"
if errorlevel 2 goto done
powershell -NoProfile -ExecutionPolicy Bypass -File launcher\shortcut.ps1
:done
pause
exit /b 0
:fail
echo.
echo SETUP FAILED. See the message above.
if not defined NOPAUSE pause
exit /b 1
