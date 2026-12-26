@echo off
REM crispz-sdxl : boot check (lot 4), the family one. GPU, then czp doctor (branch, Python,
REM torch, insightface, config, the running instance), then the choice: Fooocus UI, crispz
REM UI, or both. boot_check_rtx5090.bat remains the Fooocus tuning script.
setlocal
cd /d "%~dp0"
echo ====================================================
echo    crispz-sdxl - boot check
echo ====================================================
set "PYTHON="
if defined FOOOCUS_PYTHON set "PYTHON=%FOOOCUS_PYTHON%"
if not defined PYTHON if exist ".\python_embeded\python.exe" set "PYTHON=.\python_embeded\python.exe"
if not defined PYTHON if exist "..\python_embeded\python.exe" set "PYTHON=..\python_embeded\python.exe"
if not defined PYTHON if exist ".\venv\Scripts\python.exe" set "PYTHON=.\venv\Scripts\python.exe"
if not defined PYTHON if exist ".\.venv\Scripts\python.exe" set "PYTHON=.\.venv\Scripts\python.exe"
if not defined PYTHON (
    echo [boot] no Python found ^(python_embeded, .venv^): run install.bat first.
    pause
    exit /b 1
)

echo [boot] GPU:
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader 2>nul || echo    no nvidia-smi: no NVIDIA GPU or drivers missing ^(the fake engine still works: run_crispz.bat --fake^)
echo.
%PYTHON% -s fooocus_protocol.py doctor
set "DOCTOR=%ERRORLEVEL%"
echo.
if "%DOCTOR%"=="0" (
    echo [boot] the Fooocus app is up and answers as crispz-sdxl.
    choice /C CQ /M "   C = open the crispz UI on it, Q = quit"
    if errorlevel 2 exit /b 0
    call run_crispz.bat
    exit /b 0
)
echo [boot] no instance yet. F = start Fooocus ^(run.bat^), C = crispz UI alone ^(engine in process^),
echo        B = both ^(Fooocus first, then the crispz UI drives it^), Q = quit
choice /C FCBQ /M "   choice"
if errorlevel 4 exit /b 0
if errorlevel 3 (
    start "Fooocus2026" cmd /c run.bat
    echo [boot] waiting for Fooocus to bind its endpoints ^(up to 3 minutes^)...
    for /l %%i in (1,1,36) do (
        %PYTHON% -s fooocus_protocol.py caps --remote http://127.0.0.1:7865 >nul 2>&1 && goto :fooocus_up
        timeout /t 5 /nobreak >nul
    )
    echo [boot] Fooocus did not answer in time: the crispz UI will load its own engine. Close one of them.
    :fooocus_up
    call run_crispz.bat
    exit /b 0
)
if errorlevel 2 (
    call run_crispz.bat
    exit /b 0
)
call run.bat
