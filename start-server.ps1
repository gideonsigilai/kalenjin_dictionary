$port = 4242
$connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue | Where-Object { $_.State -eq 'Listen' }

if ($connection) {
    Write-Host "Server is already running on port $port (PID: $($connection.OwningProcess))" -ForegroundColor Yellow
} else {
    Write-Host "Starting Kale Dictionary server on port $port..." -ForegroundColor Green
    # Running in background using Start-Process
    Start-Process bun -ArgumentList "run src/server.ts" -NoNewWindow
}
