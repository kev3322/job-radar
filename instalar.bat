@echo off
setlocal
chcp 65001 >nul
title job-radar
cd /d "%~dp0"
echo.
echo  job-radar: instalador / installer
echo  ----------------------------------
echo.

rem 1) Python 3.10+ (installs it with winget if it is missing)
set "PY="
where py >nul 2>nul && py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=py -3"
if not defined PY (
  where python >nul 2>nul && python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo  Instalando Python 3.12 ^(una sola vez^)... / Installing Python 3.12 ^(only once^)...
  winget install -e --id Python.Python.3.12 --scope user
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)
if not defined PY (
  echo.
  echo  No encontre Python. Instalalo desde https://www.python.org/downloads/ marcando "Add python.exe to PATH"
  echo  y vuelve a abrir este archivo. / Python not found: install it from python.org and run this again.
  start "" https://www.python.org/downloads/
  pause
  exit /b 1
)

rem 2) Private environment in .venv with job-radar inside
if not exist ".venv\Scripts\python.exe" (
  echo  Preparando... / Preparing...
  %PY% -m venv .venv || goto :fail
)
".venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
".venv\Scripts\python.exe" -m pip install --quiet . || goto :fail

rem 3) The setup window (add --terminal to answer in this window instead)
echo  Abriendo el asistente... / Opening the setup...
".venv\Scripts\python.exe" -m job_radar setup --home "%~dp0." %*
exit /b %errorlevel%

:fail
echo.
echo  Algo fallo. Copia el mensaje de arriba y abre un issue en GitHub. / Something failed: see the message above.
pause
exit /b 1
