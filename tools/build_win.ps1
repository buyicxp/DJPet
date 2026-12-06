# Windows 打包：产出 dist\DJPet\DJPet.exe
# 用法：右键"使用 PowerShell 运行"，或在项目根执行 .\tools\build_win.ps1

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    Write-Host "没找到 .venv，先建一个：" -ForegroundColor Yellow
    Write-Host "  python -m venv .venv"
    Write-Host "  .\.venv\Scripts\pip install -r requirements-win.txt"
    exit 1
}

Get-Process DJPet -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1

& ".\.venv\Scripts\pyinstaller.exe" --noconfirm --clean "DJPet.spec"

if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$exe = "dist\DJPet\DJPet.exe"
if (Test-Path $exe) {
    $size = [math]::Round((Get-ChildItem dist\DJPet -Recurse -File |
            Measure-Object Length -Sum).Sum / 1MB, 1)
    Write-Host "OK -> $exe  ($size MB)" -ForegroundColor Green
} else {
    Write-Host "打包失败，没找到 $exe" -ForegroundColor Red
    exit 1
}