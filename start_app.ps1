Write-Host "🌾 Starting SmartCrop Application..." -ForegroundColor Green
Write-Host ""

Write-Host "📦 Checking dependencies..." -ForegroundColor Yellow
try {
    python -c "import flask, requests" 2>$null
    Write-Host "✅ All packages are ready!" -ForegroundColor Green
} catch {
    Write-Host "📥 Installing packages..." -ForegroundColor Yellow
    pip install flask requests --user
}

Write-Host ""
Write-Host "🚀 Starting Flask server..." -ForegroundColor Cyan
Write-Host "🌐 Your app will be available at: http://localhost:5000" -ForegroundColor Magenta
Write-Host ""

python app.py
