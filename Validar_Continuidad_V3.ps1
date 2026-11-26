param(
    [string]$ComposeDir = 'D:\ITM\20262\TAeBD\Taller 2\TrackAmazonas_Demo_V3',
    [string]$PythonExe = 'D:\ITM\20262\TAeBD\Taller 3\TrackAmazonas_Lakehouse\.venv\Scripts\python.exe'
)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath $PythonExe)) { throw 'Indica -PythonExe con el entorno que tiene requirements.txt instalado.' }
    & $PythonExe -m taller4.continuidad --compose-dir $ComposeDir
    if ($LASTEXITCODE -ne 0) { throw 'No se certificó continuidad. Consulta continuidad_v3\<id>\continuidad_v3.json.' }
} finally {
    Pop-Location
}
