@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ligando o Cerebro da Sol no Claude Code
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY (echo Python nao encontrado. & pause & exit /b 1)
%PY% instalar_claude_code.py
echo.
pause
