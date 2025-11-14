#!/usr/bin/env bash

# Elastic Beanstalk Deployment Script for Amazon Product Optimizer Backend

set -e

echo "🚀 Starting Elastic Beanstalk deployment..."

# Check if EB CLI is installed
if ! command -v eb &> /dev/null; then
    echo "❌ EB CLI not found. Installing..."
    pip install awsebcli
fi

# Check if AWS CLI is configured
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS CLI not configured. Please run 'aws configure' first."
    exit 1
fi

# Application name
APP_NAME="amazon-product-optimizer-backend"
ENV_NAME="amazon-product-optimizer-backend-env"

echo "📦 Application: $APP_NAME"
echo "🌍 Environment: $ENV_NAME"

# Initialize EB application if it doesn't exist
if [ ! -d ".elasticbeanstalk" ]; then
    echo "🔧 Initializing Elastic Beanstalk application..."
    eb init $APP_NAME --platform "Python 3.11 running on 64bit Amazon Linux 2" --region us-west-2
else
    echo "✅ Elastic Beanstalk already initialized"
fi

# Create environment if it doesn't exist
if ! eb list | grep -q "$ENV_NAME"; then
    echo "🏗️ Creating environment..."
    eb create $ENV_NAME \
        --platform "Python 3.11 running on 64bit Amazon Linux 2" \
        --instance-type t3.medium \
        --envvars "FLASK_DEBUG=false"
else
    echo "✅ Environment already exists"
fi

# Set environment variables
echo "🔧 Setting environment variables..."
eb setenv \
    AWS_REGION=us-west-2 \
    AWS_DEFAULT_REGION=us-west-2 \
    FLASK_HOST=0.0.0.0 \
    FLASK_PORT=8000 \
    FLASK_DEBUG=false \
    UPLOAD_FOLDER=uploads \
    MAX_FILE_SIZE_MB=5 \
    BEDROCK_IMAGE_REGION=us-west-2 \
    BEDROCK_VIDEO_REGION=us-east-1

# Deploy the application
echo "🚀 Deploying application..."
eb deploy $ENV_NAME

# Get the environment URL
echo "📡 Getting environment URL..."
ENV_URL=$(eb status $ENV_NAME | grep "CNAME" | awk '{print $2}')

echo ""
echo "✅ Deployment completed!"
echo "🌐 Application URL: http://$ENV_URL"
echo ""
echo "📋 Next steps:"
echo "1. Update your frontend to use the new backend URL"
echo "2. Test the health endpoint: http://$ENV_URL/health"
echo "3. Monitor logs with: eb logs $ENV_NAME"
echo ""
echo "🔍 Useful commands:"
echo "  eb status $ENV_NAME          # Check environment status"
echo "  eb logs $ENV_NAME            # View application logs"
echo "  eb ssh $ENV_NAME             # SSH into EC2 instance"
echo "  eb terminate $ENV_NAME       # Terminate environment"
