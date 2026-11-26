@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Primero ejecute Preparar_Entorno.cmd.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -c "import json,pathlib,webbrowser; p=pathlib.Path.cwd(); r=json.loads((p/'evidencia_consolidada/latest_full.json').read_text(encoding='utf-8')); webbrowser.open((p/r['path']/'reporte.html').as_uri())"
