# Initialize Git repository and perform initial commit
Write-Host "Initializing Git repository for TTS Storytelling project..." -ForegroundColor Cyan

# Initialize Git repository if not already initialized
if (-not (Test-Path ".git")) {
    git init
    Write-Host "Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "Git repository already exists" -ForegroundColor Yellow
}

# Add all files
git add .

# Show status
git status

Write-Host "`nReady to make initial commit." -ForegroundColor Cyan
Write-Host "To complete setup, run:" -ForegroundColor Yellow
Write-Host "git commit -m 'Initial commit of TTS Storytelling project'" -ForegroundColor Yellow
Write-Host "git remote add origin https://github.com/yourusername/text_to_speech.git" -ForegroundColor Yellow
Write-Host "git push -u origin main" -ForegroundColor Yellow