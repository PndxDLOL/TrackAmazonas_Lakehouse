@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Primero ejecute Preparar_Entorno.cmd.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" demo_consolidado.py
pause
