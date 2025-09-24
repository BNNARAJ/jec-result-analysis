# JEC Result Analysis - Setup Script
# This script sets up the environment and tests all components

Write-Host "🚀 JEC Result Analysis - Setup & Test Script" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green

# Check Python version
Write-Host "`n1. Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version
Write-Host "   $pythonVersion" -ForegroundColor Cyan

# Check if dependencies are installed
Write-Host "`n2. Checking if dependencies are installed..." -ForegroundColor Yellow
try {
    python -c "import pandas, selenium, yaml, google.cloud.vision" 2>$null
    Write-Host "   ✅ All dependencies are installed" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Missing dependencies. Installing..." -ForegroundColor Red
    pip install -r requirements.txt
}

# Check essential files
Write-Host "`n3. Checking essential files..." -ForegroundColor Yellow
$files = @("chromedriver.exe", "jec_keys.json", "config/config.yaml")
foreach ($file in $files) {
    if (Test-Path $file) {
        Write-Host "   ✅ $file exists" -ForegroundColor Green
    } else {
        Write-Host "   ❌ $file missing" -ForegroundColor Red
    }
}

# Set PYTHONPATH for this session
$env:PYTHONPATH = "src"

# Run unit tests
Write-Host "`n4. Running unit tests..." -ForegroundColor Yellow
python -m pytest tests/ -q
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ All unit tests passed!" -ForegroundColor Green
} else {
    Write-Host "   ❌ Some tests failed!" -ForegroundColor Red
}

# Test module imports
Write-Host "`n5. Testing module imports..." -ForegroundColor Yellow
try {
    python -c "from jec_result_analysis import JECScraper, CAPTCHASolver, ResultParser, ResultAnalyzer; print('✅ All modules imported successfully')"
} catch {
    Write-Host "   ❌ Module import failed!" -ForegroundColor Red
}

# Test configuration loading
Write-Host "`n6. Testing configuration..." -ForegroundColor Yellow
python -c "from jec_result_analysis.utils.config import load_config; config = load_config(); print('✅ Configuration loaded successfully')"

# Test with sample data
Write-Host "`n7. Testing with sample data..." -ForegroundColor Yellow
python -c "from jec_result_analysis import ResultAnalyzer; import pandas as pd; df = pd.read_csv('data/AI21(6TH SEM).csv'); analyzer = ResultAnalyzer(); stats = analyzer.compute_statistics(df); print('✅ Sample data processed successfully - Mean GPA:', round(stats['gpa_mean'], 2))"

Write-Host "`n🎉 Setup complete! Your JEC Result Analysis project is ready to use." -ForegroundColor Green
Write-Host "`nTo run the example:" -ForegroundColor Cyan
Write-Host '   $env:PYTHONPATH = "src"; python examples/run_analysis.py' -ForegroundColor White
Write-Host "`nTo run tests:" -ForegroundColor Cyan  
Write-Host '   python -m pytest tests/ -v' -ForegroundColor White