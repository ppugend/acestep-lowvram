@echo off
setlocal
cd /d "%~dp0"
where git >nul 2>nul || (echo Git is missing. Install it with:  winget install Git.Git & goto fail)
where uv >nul 2>nul || (echo uv is missing. Install it with:  winget install astral-sh.uv   then open a new window. & goto fail)
set /p VER=<ACESTEP_VERSION
echo Getting ACE-Step %VER%
if not exist "ACE-Step-1.5\.git" git init -q ACE-Step-1.5 || goto fail
git -C ACE-Step-1.5 fetch -q --depth 1 https://github.com/ACE-Music/ACE-Step-1.5.git %VER% || goto fail
git -C ACE-Step-1.5 -c advice.detachedHead=false checkout -q FETCH_HEAD || goto fail
echo Installing libraries (about 7 GB the first time)
pushd ACE-Step-1.5
uv sync || (popd & goto fail)
popd
ACE-Step-1.5\.venv\Scripts\python.exe -X utf8 launcher\check.py || goto fail
echo.
echo Setup finished. Run start.bat. The first start also downloads the models (about 10 GB).
if not defined NOPAUSE pause
exit /b 0
:fail
echo.
echo SETUP FAILED. See the message above.
if not defined NOPAUSE pause
exit /b 1
