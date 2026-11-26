@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto fallo
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fallo
echo Entorno listo. Abra Iniciar_Demo.cmd.
pause
exit /b 0
:fallo
echo No se pudo preparar el entorno. Revise Python 3.12 o posterior y la conexion para instalar dependencias.
pause
exit /b 1
