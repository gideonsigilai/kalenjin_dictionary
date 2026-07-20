$port = 4242
$connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue | Where-Object { $_.State -eq 'Listen' }

if ($connection) {
    $processId = $connection.OwningProcess
    Write-Host "Stopping server on port $port (PID: $processId)..." -ForegroundColor Yellow
    try {
        Stop-Process -Id $processId -Force
        Write-Host "Server stopped successfully." -ForegroundColor Green
    } catch {
        Write-Host "Failed to stop process $processId. You might need to run as administrator." -ForegroundColor Red
    }
} else {
    Write-Host "Server is not up on port $port." -ForegroundColor Cyan
}
