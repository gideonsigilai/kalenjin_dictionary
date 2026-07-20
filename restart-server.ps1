Write-Host "--- Restarting Server ---" -ForegroundColor White
.\stop-server.ps1
Start-Sleep -Seconds 1
.\start-server.ps1
Write-Host "-------------------------" -ForegroundColor White
