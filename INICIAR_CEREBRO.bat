@echo off
chcp 65001 >nul
cd /d "%~dp0"
where pythonw >nul 2>nul && (start "" pythonw app.py & goto fim)
where python >nul 2>nul && (python app.py & goto fim)
where py >nul 2>nul && (py app.py & goto fim)
echo Python nao encontrado. Rode o INSTALAR.bat primeiro.
pause
:fim
