# Quick Setup Script for AWS Cognito Configuration

Write-Host "================================" -ForegroundColor Cyan
Write-Host " AWS Cognito Setup Wizard" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Get AWS Region
Write-Host "Enter your AWS Region (e.g., us-east-1, us-west-2): " -NoNewline -ForegroundColor Yellow
$region = Read-Host

# Get User Pool ID
Write-Host "Enter your Cognito User Pool ID (e.g., us-east-1_AbCdEfGhI): " -NoNewline -ForegroundColor Yellow
$userPoolId = Read-Host

# Get App Client ID
Write-Host "Enter your App Client ID: " -NoNewline -ForegroundColor Yellow
$clientId = Read-Host

# Create .env file content
$envContent = @"
# API Configuration
REACT_APP_API_ENDPOINT=http://localhost:8000

# AWS Cognito Configuration
REACT_APP_AWS_REGION=$region
REACT_APP_USER_POOL_ID=$userPoolId
REACT_APP_USER_POOL_CLIENT_ID=$clientId
"@

# Write to .env file
$envPath = Join-Path $PSScriptRoot "amazon-optimizer\.env"
$envContent | Out-File -FilePath $envPath -Encoding UTF8

Write-Host ""
Write-Host "✅ Configuration saved to .env file!" -ForegroundColor Green
Write-Host ""
Write-Host "Your configuration:" -ForegroundColor Cyan
Write-Host "  Region: $region" -ForegroundColor White
Write-Host "  User Pool ID: $userPoolId" -ForegroundColor White
Write-Host "  Client ID: $clientId" -ForegroundColor White
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Start the app: npm start" -ForegroundColor White
Write-Host "2. Navigate to http://localhost:3000" -ForegroundColor White
Write-Host "3. Click 'Create Account' to sign up" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
