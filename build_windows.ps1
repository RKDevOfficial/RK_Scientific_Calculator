$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv_new\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Project virtual environment not found.' }
& $python -m pytest tests -q
if ($LASTEXITCODE -ne 0) { throw 'Tests failed; build stopped.' }
& $python -m PyInstaller --noconfirm --clean --windowed --onedir --name RK_Scientific_Calculator main.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build failed.' }
Write-Host 'Executable: dist\RK_Scientific_Calculator\RK_Scientific_Calculator.exe'
Write-Host 'Keep the entire distribution directory together. Packaged history is separate from source history.'

