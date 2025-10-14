# Start FastAPI Server for Testing
Write-Host "="*70
Write-Host "Starting FastAPI Server for Testing"
Write-Host "="*70
Write-Host ""
Write-Host "Server will start on: http://localhost:8000"
Write-Host "Health check: http://localhost:8000/health"
Write-Host "API docs: http://localhost:8000/docs"
Write-Host ""
Write-Host "Press Ctrl+C to stop the server"
Write-Host ""
Write-Host "="*70
Write-Host ""

cd d:\Apps\text_to_speech
python -m uvicorn web_interface.fastapi_app.main:app --reload --host 0.0.0.0 --port 8000

