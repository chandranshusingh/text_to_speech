# Run FastAPI Integration Tests
Write-Host "="*70
Write-Host "FastAPI Integration Tests"
Write-Host "="*70
Write-Host ""
Write-Host "⚠️  IMPORTANT: Make sure FastAPI server is running first!"
Write-Host ""
Write-Host "To start server in another terminal:"
Write-Host "   powershell .\start_server_for_testing.ps1"
Write-Host ""
Write-Host "="*70
Write-Host ""

$continue = Read-Host "Is the server running? (y/n)"

if ($continue -eq "y" -or $continue -eq "Y") {
    Write-Host ""
    Write-Host "Running tests..."
    Write-Host ""
    cd d:\Apps\text_to_speech
    python tests\integration\test_fastapi_endpoints.py
} else {
    Write-Host ""
    Write-Host "Please start the server first, then run this script again."
}

