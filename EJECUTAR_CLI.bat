@echo off
title AutoFotos - CLI Launcher
cd /d "%~dp0"
python autofotos_cli.py
if %errorlevel% neq 0 (
    echo.
    echo Ocurrio un error al intentar iniciar el script CLI.
    echo.
    pause
)
