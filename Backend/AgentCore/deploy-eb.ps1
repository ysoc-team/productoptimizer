# Elastic Beanstalk Deployment Script for Amazon Product Optimizer Backend
# PowerShell version for Windows

param(
    [string]$AppName = "amazon-product-optimizer-backend",
    [string]$EnvName = "amazon-product-optimizer-backend-env",
    [string]$Region = "us-west-2"
)

Write-Host "🚀 Starting Elastic Beanstalk deployment..." -ForegroundColor Green

# Check if EB CLI is installed
try {
    $ebVersion = & eb --version 2>$null
    Write-Host "✅ EB CLI found: $ebVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ EB CLI not found. Installing..." -ForegroundColor Red
    pip install awsebcli
}

# Check if AWS CLI is configured
try {
    $awsIdentity = aws sts get-caller-identity 2>$null
    Write-Host "✅ AWS CLI configured" -ForegroundColor Green
} catch {
    Write-Host "❌ AWS CLI not configured. Please run 'aws configure' first." -ForegroundColor Red
    exit 1
}

Write-Host "📦 Application: $AppName" -ForegroundColor Blue
Write-Host "🌍 Environment: $EnvName" -ForegroundColor Blue
Write-Host "📍 Region: $Region" -ForegroundColor Blue

# Initialize EB application if it doesn't exist
if (!(Test-Path ".elasticbeanstalk")) {
    Write-Host "🔧 Initializing Elastic Beanstalk application..." -ForegroundColor Yellow
    eb init $AppName --platform "Python 3.11 running on 64bit Amazon Linux 2" --region $Region
} else {
    Write-Host "✅ Elastic Beanstalk already initialized" -ForegroundColor Green
}

# Check if environment exists
$envExists = eb list | Select-String $EnvName
if (!$envExists) {
    Write-Host "🏗️ Creating environment..." -ForegroundColor Yellow
    eb create $EnvName --platform "Python 3.11 running on 64bit Amazon Linux 2" --instance-type t3.medium --region $Region
} else {
    Write-Host "✅ Environment already exists" -ForegroundColor Green
}

# Set environment variables
Write-Host "🔧 Setting environment variables..." -ForegroundColor Yellow
eb setenv AWS_REGION=$Region AWS_DEFAULT_REGION=$Region FLASK_HOST=0.0.0.0 FLASK_PORT=8000 FLASK_DEBUG=false UPLOAD_FOLDER=uploads MAX_FILE_SIZE_MB=5 BEDROCK_IMAGE_REGION=us-west-2 BEDROCK_VIDEO_REGION=us-east-1

# Deploy the application
Write-Host "🚀 Deploying application..." -ForegroundColor Yellow
eb deploy $EnvName

# Get the environment URL
Write-Host "📡 Getting environment URL..." -ForegroundColor Yellow
$envStatus = eb status $EnvName
$envUrl = ($envStatus | Select-String "CNAME").ToString().Split(":")[1].Trim()

Write-Host "" -ForegroundColor White
Write-Host "✅ Deployment completed!" -ForegroundColor Green
Write-Host "🌐 Application URL: http://$envUrl" -ForegroundColor Cyan
Write-Host "" -ForegroundColor White
Write-Host "📋 Next steps:" -ForegroundColor Yellow
Write-Host "1. Update your frontend to use the new backend URL" -ForegroundColor White
Write-Host "2. Test the health endpoint: http://$envUrl/health" -ForegroundColor White
Write-Host "3. Monitor logs with: eb logs $EnvName" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "🔍 Useful commands:" -ForegroundColor Yellow
Write-Host "  eb status $EnvName          # Check environment status" -ForegroundColor White
Write-Host "  eb logs $EnvName            # View application logs" -ForegroundColor White
Write-Host "  eb ssh $EnvName             # SSH into EC2 instance" -ForegroundColor White
Write-Host "  eb terminate $EnvName       # Terminate environment" -ForegroundColor White
