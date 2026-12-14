@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Instalando o Cerebro da Sol
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY (
  echo.
  echo  Nao achei o Python neste computador.
  echo  Vou abrir a pagina de download. Instale e MARQUE a opcao "Add python.exe to PATH".
  echo  Depois de instalar, de dois cliques neste INSTALAR.bat de novo.
  echo.
  start "" https://www.python.org/downloads/
  pause & exit /b 1
)

for /f "delims=" %%i in ('%PY% -c "import sys,os;print(os.path.join(os.path.dirname(sys.executable),'pythonw.exe'))"') do set "PYW=%%i"
if not exist "%PYW%" (
  echo Nao achei o pythonw.exe do seu Python. Reinstale o Python pelo python.org.
  pause & exit /b 1
)

echo [1/3] Instalando as bibliotecas (pywebview, pystray, pillow, psutil)...
"%PYW:pythonw.exe=python.exe%" -m pip install --quiet --upgrade -r requirements.txt
if errorlevel 1 (echo Falhou ao instalar as bibliotecas. Confira a internet e tente de novo. & pause & exit /b 1)

echo [2/3] Criando o atalho na area de trabalho...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut($d+'\Cerebro da Sol.lnk'); $s.TargetPath='%PYW%'; $s.Arguments='\"%~dp0app.py\"'; $s.WorkingDirectory='%~dp0'; $s.IconLocation='%~dp0static\sol.ico'; $s.Description='Cerebro da Sol'; $s.Save()"

echo [3/3] Ligando o "iniciar com o Windows"...
"%PYW%" app.py --ativar-inicio

echo.
echo Pronto! O Cerebro vai abrir agora. O icone fica perto do relogio.
echo Se algo der errado, o motivo fica em cerebro_log.txt nesta pasta.
start "" "%PYW%" app.py
timeout /t 4 >nul
