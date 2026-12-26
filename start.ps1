Write-Host "LogicLens を起動しています..." -ForegroundColor Cyan

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $root "backend"
$frontendDir = Join-Path $root "frontend"
$venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"

$backendProc = Start-Process -FilePath $venvPython `
  -ArgumentList "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000" `
  -WorkingDirectory $backendDir `
  -PassThru

Write-Host "Python FastAPI サーバーを起動しました (http://127.0.0.1:8000)" -ForegroundColor Green
Write-Host "React + Vite フロントエンドを起動します (http://localhost:5173)..." -ForegroundColor Green
Write-Host "終了するには Ctrl+C を押してください。" -ForegroundColor Yellow

try {
  Push-Location $frontendDir
  & npm.cmd run dev
} finally {
  Pop-Location
  if ($backendProc -and !$backendProc.HasExited) {
    Stop-Process -Id $backendProc.Id -Force
    Write-Host "Python バックエンドを停止しました。" -ForegroundColor Gray
  }
}
