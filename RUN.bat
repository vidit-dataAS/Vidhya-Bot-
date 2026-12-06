@echo off
REM ====================================================================
REM  Vidhya Bot - double-click launcher
REM  Runs start-all.ps1 bypassing the PowerShell execution policy.
REM ====================================================================
title Vidhya Bot Launcher
echo Starting Vidhya Bot...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-all.ps1"
pause
