@echo off
REM crispz-sdxl : installation (lot 4). Idempotent : relance-le autant que tu veux.
REM 1. Python : python_embeded (paquet Fooocus) ou un venv .venv cree avec py -3.10 / 3.11
REM 2. torch (TORCH_COMMAND pour changer, ex. cu128 sur RTX 5090, voir readme custom-30)
REM 3. requirements_versions.txt (Fooocus) + requirements_crispz.txt (insightface)
REM 4. config.txt depuis config-sample.txt s'il n'existe pas, puis czp doctor.
setlocal
cd /d "%~dp0"
echo ====================================================
echo    crispz-sdxl - install
echo ====================================================

set "PYTHON="
if defined FOOOCUS_PYTHON set "PYTHON=%FOOOCUS_PYTHON%"
if not defined PYTHON if exist ".\python_embeded\python.exe" set "PYTHON=.\python_embeded\python.exe"
if not defined PYTHON if exist "..\python_embeded\python.exe" set "PYTHON=..\python_embeded\python.exe"
if not defined PYTHON if exist ".\venv\Scripts\python.exe" set "PYTHON=.\venv\Scripts\python.exe"
if not defined PYTHON if exist ".\.venv\Scripts\python.exe" set "PYTHON=.\.venv\Scripts\python.exe"
if not defined PYTHON (
    echo [install] no python_embeded and no venv: creating .venv
    where py >nul 2>&1 || (echo [install] ERROR: the Python launcher "py" is missing. Install Python 3.10 or 3.11 from python.org. & pause & exit /b 1)
    py -3.10 -m venv .venv 2>nul || py -3.11 -m venv .venv || (echo [install] ERROR: Python 3.10 or 3.11 is required ^(the pinned torch and gradio have no wheels past 3.12^). & pause & exit /b 1)
    set "PYTHON=.\.venv\Scripts\python.exe"
)
echo [install] python: %PYTHON%
%PYTHON% --version || (pause & exit /b 1)

echo [install] pip, wheel
%PYTHON% -m pip install --upgrade pip wheel --quiet

if not defined TORCH_COMMAND set "TORCH_COMMAND=pip install torch==2.1.0 torchvision==0.16.0 --extra-index-url https://download.pytorch.org/whl/cu121"
%PYTHON% -c "import torch" >nul 2>&1 && (echo [install] torch already present, kept ^(set TORCH_COMMAND and delete it to change^)) || (
    echo [install] %TORCH_COMMAND%
    %PYTHON% -m %TORCH_COMMAND% || (echo [install] ERROR: torch install failed & pause & exit /b 1)
)

echo [install] requirements_versions.txt
%PYTHON% -m pip install -r requirements_versions.txt || (echo [install] ERROR: Fooocus requirements failed & pause & exit /b 1)
echo [install] requirements_crispz.txt ^(insightface for the faces op^)
%PYTHON% -m pip install -r requirements_crispz.txt || echo [install] WARNING: insightface did not install: faces stay off ^(caps.supports.faces false^), everything else works.

if not exist config.txt (
    copy config-sample.txt config.txt >nul
    echo [install] config.txt created from config-sample.txt ^(edit crispz.out_dir, ports...^)
)

echo.
echo [install] diagnosis:
%PYTHON% -s fooocus_protocol.py doctor
echo.
echo [install] done. run.bat = Fooocus UI, run_crispz.bat = crispz UI, czp.bat = CLI.
pause
