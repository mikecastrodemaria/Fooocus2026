@echo off
REM crispz-sdxl : the family UI (app.py). Drives the running Fooocus2026 app when
REM there is one (run.bat), else loads the SDXL engine itself. Options: see app.py --help.
cd /d "%~dp0"

set "PYTHON="
if defined FOOOCUS_PYTHON set "PYTHON=%FOOOCUS_PYTHON%"
if not defined PYTHON if exist ".\python_embeded\python.exe" set "PYTHON=.\python_embeded\python.exe"
if not defined PYTHON if exist "..\python_embeded\python.exe" set "PYTHON=..\python_embeded\python.exe"
if not defined PYTHON if exist ".\venv\Scripts\python.exe" set "PYTHON=.\venv\Scripts\python.exe"
if not defined PYTHON if exist ".\.venv\Scripts\python.exe" set "PYTHON=.\.venv\Scripts\python.exe"
if not defined PYTHON where py >nul 2>&1 && set "PYTHON=py -3.10"
if not defined PYTHON set "PYTHON=python"

%PYTHON% -s app.py %*
pause
