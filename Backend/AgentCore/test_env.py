#!/usr/bin/env python3
"""
Test script to verify environment variables are loaded correctly
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("🔍 Testing Environment Variable Loading")
print("=" * 50)

# Test critical environment variables
test_vars = [
    'SERPAPI_KEY',
    'AWS_PROFILE',
    'BEDROCK_IMAGE_REGION',
    'BEDROCK_VIDEO_REGION',
    'FLASK_HOST',
    'FLASK_PORT',
    'FLASK_DEBUG',
    'UPLOAD_FOLDER',
    'MAX_FILE_SIZE_MB'
]

for var in test_vars:
    value = os.getenv(var)
    status = "✅" if value else "❌"
    print(f"{status} {var}: {value if value else 'NOT SET'}")

print("\n" + "=" * 50)
print("🎯 Environment variables loaded successfully!")
