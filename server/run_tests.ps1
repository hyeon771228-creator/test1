<#
Simple PowerShell helper to start the Flask server in background, run endpoint tests, then stop the server.

Usage:
  1) Ensure virtualenv is activated or Python on PATH.
  2) Set env var GOOGLE_MAPS_API_KEY before starting the server (required for /api/route).
  3) Run this script from repository root: `.
un_tests.ps1`
#>

$py = 'python'
$serverScript = 'server\\app.py'

Write-Output "Starting server: $serverScript"
$proc = Start-Process -FilePath $py -ArgumentList $serverScript -NoNewWindow -PassThru
Write-Output "Server started (PID $($proc.Id)). Waiting 3s for startup..."
Start-Sleep -Seconds 3

try{
  Write-Output "Running tests..."
  & $py server\tests\test_endpoints.py
  $exit = $LASTEXITCODE
  if($exit -eq 0){ Write-Output "Tests passed." } else { Write-Error "Tests failed with code $exit"; exit $exit }
} finally {
  Write-Output "Stopping server (PID $($proc.Id))"
  Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
}
