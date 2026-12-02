@echo off
cd /d "%~dp0"
if exist "%~dp0runtime\python.exe" (
    "%~dp0runtime\python.exe" "%~dp0iniciar_ev3.py" %*
) else (
    where py >nul 2>&1
    if errorlevel 1 (
        python "%~dp0iniciar_ev3.py" %*
    ) else (
        py -3 "%~dp0iniciar_ev3.py" %*
    )
)
set "EV3_EXIT=%ERRORLEVEL%"
if not "%EV3_EXIT%"=="0" echo EV3 se detuvo con codigo %EV3_EXIT%. Revisa el mensaje anterior.
pause
exit /b %EV3_EXIT%
