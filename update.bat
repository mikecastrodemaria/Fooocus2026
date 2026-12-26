@echo off
REM crispz-sdxl : mise a jour (lot 4). Avance rapide git sur la branche courante, seulement
REM quand update_check.py --guard la juge sure (custom-19 : jamais par-dessus un fichier
REM modifie localement), puis les requirements. Ne touche pas a torch.
setlocal
cd /d "%~dp0"
set "PYTHON="
if defined FOOOCUS_PYTHON set "PYTHON=%FOOOCUS_PYTHON%"
if not defined PYTHON if exist ".\python_embeded\python.exe" set "PYTHON=.\python_embeded\python.exe"
if not defined PYTHON if exist "..\python_embeded\python.exe" set "PYTHON=..\python_embeded\python.exe"
if not defined PYTHON if exist ".\venv\Scripts\python.exe" set "PYTHON=.\venv\Scripts\python.exe"
if not defined PYTHON if exist ".\.venv\Scripts\python.exe" set "PYTHON=.\.venv\Scripts\python.exe"
if not defined PYTHON set "PYTHON=python"

echo [update] branch:
git rev-parse --abbrev-ref HEAD || (echo [update] not a git checkout & pause & exit /b 1)
git fetch --quiet || echo [update] WARNING: GitHub unreachable, local state kept
%PYTHON% -s update_check.py --guard
if errorlevel 11 (
    echo [update] BLOCKED: a commit to fetch touches a file modified here. Nothing changed.
    echo          Commit or stash your changes, or run: git status
    pause
    exit /b 11
)
git pull --ff-only || (echo [update] pull failed, nothing changed & pause & exit /b 1)
echo [update] requirements
%PYTHON% -m pip install -r requirements_versions.txt --quiet
%PYTHON% -m pip install -r requirements_crispz.txt --quiet || echo [update] WARNING: insightface not installed, faces stay off
echo.
%PYTHON% -s fooocus_protocol.py doctor
pause
