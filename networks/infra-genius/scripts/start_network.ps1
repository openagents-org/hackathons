# Start InfraGenius Network (Windows PowerShell)

Write-Host "🚀 Starting InfraGenius Network..." -ForegroundColor Cyan

# Check for .env file
if (-not (Test-Path ".env")) {
    Write-Host "❌ Error: .env file not found" -ForegroundColor Red
    Write-Host "   Copy .env.example to .env and add your API keys"
    exit 1
}

# Load environment variables
Get-Content .env | ForEach-Object {
    if ($_ -match "^([^#][^=]+)=(.*)$") {
        [Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), "Process")
    }
}

# Check required keys
if (-not $env:E2B_API_KEY) {
    Write-Host "❌ Error: E2B_API_KEY not set" -ForegroundColor Red
    exit 1
}

if (-not $env:GROQ_API_KEY -and -not $env:CUSTOM_API_KEY) {
    Write-Host "❌ Error: GROQ_API_KEY or CUSTOM_API_KEY not set" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Environment loaded" -ForegroundColor Green

# Start the network
Write-Host "📡 Starting OpenAgents network on port 8700..." -ForegroundColor Yellow
openagents network start .
