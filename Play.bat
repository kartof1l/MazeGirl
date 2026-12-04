@echo off
setlocal
title MazeGirl
cd /d "%~dp0"
echo ========================================
echo   MazeGirl launcher
echo ========================================
echo.
where py >nul 2>nul && set "PYEXE=py -3"
if not defined PYEXE where python >nul 2>nul && set "PYEXE=python"
if not defined PYEXE (
    echo [ERROR] Python not found
    pause
    exit /b 1
)
echo [OK] %PYEXE%
%PYEXE% -m pip install --quiet --disable-pip-version-check vosk websockets
echo.
%PYEXE% launcher.py
pause