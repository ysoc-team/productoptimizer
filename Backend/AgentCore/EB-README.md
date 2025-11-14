# Elastic Beanstalk Deployment for Amazon Product Optimizer Backend

This directory contains the backend API for the Amazon Product Optimizer application, configured for deployment on AWS Elastic Beanstalk.

## 🚀 Quick Deployment

### Prerequisites
1. AWS CLI configured with appropriate permissions
2. EB CLI installed (`pip install awsebcli`)
3. Python 3.11+ environment

### Deploy to Elastic Beanstalk

**Windows (PowerShell):**
```powershell
.\deploy-eb.ps1
```

**Linux/Mac:**
```bash
chmod +x deploy-eb.sh
./deploy-eb.sh
```

Or manually:
```bash
eb init amazon-product-optimizer-backend --platform "Python 3.11 running on 64bit Amazon Linux 2" --region us-west-2
eb create amazon-product-optimizer-backend-env --instance-type t3.medium
eb deploy
```

## 📁 Project Structure

- `api.py` - Main Flask application
- `main.py` - AI agent core logic
- `requirements.txt` - Python dependencies
- `Procfile` - Process definition for EB
- `.ebextensions/` - EB configuration files
- `Tools/` - WooCommerce and WordPress integration tools
- `Keys/` - Service account keys (not deployed)

## ⚙️ Configuration

### Environment Variables
The following environment variables are automatically configured:

- `AWS_REGION=us-west-2`
- `FLASK_HOST=0.0.0.0`
- `FLASK_PORT=8000`
- `FLASK_DEBUG=false`
- `UPLOAD_FOLDER=uploads`
- `MAX_FILE_SIZE_MB=5`
- `BEDROCK_IMAGE_REGION=us-west-2`
- `BEDROCK_VIDEO_REGION=us-east-1`

### Additional Variables to Set
After deployment, you may need to set these sensitive variables:

```bash
eb setenv SERPAPI_KEY=your_serpapi_key
eb setenv AWS_PROFILE=your_aws_profile
```

## 🔍 Monitoring & Troubleshooting

### Check Application Status
```bash
eb status
eb health
```

### View Logs
```bash
eb logs
eb logs --stream  # Stream logs in real-time
```

### SSH Access
```bash
eb ssh
```

### Common Issues

1. **Timeout during deployment**: Increase instance type or check dependencies
2. **Missing dependencies**: Check `requirements.txt` and `.ebextensions` config
3. **Environment variables**: Use `eb setenv` to update after deployment
4. **Health check failures**: Check `/health` endpoint and application logs

## 📡 API Endpoints

Once deployed, your API will be available at:
- Health check: `GET /health`
- Product optimization: `POST /optimize`
- Image transformation: `POST /transform-image`
- Video generation: `POST /generate-video`
- WordPress integration: `/wordpress/*`
- Chat agent: `/chat/*`

## 🛠️ Development

For local development:
```bash
pip install -r requirements.txt
python api.py
```

## 🧹 Cleanup

To terminate the environment:
```bash
eb terminate amazon-product-optimizer-backend-env
```

## 📞 Support

For issues with this deployment:
1. Check EB logs: `eb logs`
2. Verify environment variables: `eb printenv`
3. Test locally first
4. Check AWS service limits and permissions
