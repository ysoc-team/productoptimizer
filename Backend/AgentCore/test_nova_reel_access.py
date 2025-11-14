"""
Nova Reel Diagnostic Tool
Tests all available APIs to determine how to access Nova Reel video generation.
"""

import boto3
import json
import os

import os
os.environ["AWS_PROFILE"] = os.getenv("AWS_PROFILE", "clarivate-lscs-scratch")
REGION = "us-east-1"

print("=" * 80)
print("NOVA REEL DIAGNOSTIC TOOL")
print("=" * 80)

# Test 1: Check if model is accessible
print("\n1️⃣  Checking Nova Reel Model Access...")
try:
    bedrock = boto3.client('bedrock', region_name=REGION)
    
    # List foundation models
    response = bedrock.list_foundation_models(
        byProvider='Amazon'
    )
    
    nova_models = [m for m in response.get('modelSummaries', []) if 'nova' in m.get('modelId', '').lower()]
    
    print(f"✅ Found {len(nova_models)} Nova models:")
    for model in nova_models:
        print(f"   - {model.get('modelId')}")
        print(f"     Name: {model.get('modelName')}")
        print(f"     Output Modalities: {model.get('outputModalities')}")
        print(f"     Inference Types: {model.get('inferenceTypesSupported')}")
        print()
    
    if not nova_models:
        print("⚠️  No Nova models found! Nova Reel may not be available in your account/region.")
    
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Try InvokeModel
print("\n2️⃣  Testing InvokeModel API...")
try:
    bedrock_runtime = boto3.client('bedrock-runtime', region_name=REGION)
    
    request_body = {
        "taskType": "TEXT_VIDEO",
        "textToVideoParams": {
            "text": "A rotating product on white background"
        },
        "videoGenerationConfig": {
            "durationSeconds": 6,
            "fps": 24,
            "dimension": "1280x720",
            "seed": 0
        }
    }
    
    for model_id in ["amazon.nova-reel-v1:0", "amazon.nova-reel-v1:1"]:
        print(f"\n   Testing {model_id}...")
        try:
            response = bedrock_runtime.invoke_model(
                modelId=model_id,
                body=json.dumps(request_body)
            )
            print(f"   ✅ InvokeModel works with {model_id}!")
            break
        except Exception as e:
            print(f"   ❌ {str(e)[:100]}")

except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Try Converse API
print("\n3️⃣  Testing Converse API...")
try:
    bedrock_runtime = boto3.client('bedrock-runtime', region_name=REGION)
    
    for model_id in ["amazon.nova-reel-v1:0", "amazon.nova-reel-v1:1"]:
        print(f"\n   Testing {model_id}...")
        try:
            response = bedrock_runtime.converse(
                modelId=model_id,
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": "A rotating product"}]
                    }
                ]
            )
            print(f"   ✅ Converse API works with {model_id}!")
            break
        except Exception as e:
            print(f"   ❌ {str(e)[:100]}")

except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: Try Async Invocation
print("\n4️⃣  Testing Async Invocation API...")
try:
    bedrock_runtime = boto3.client('bedrock-runtime', region_name=REGION)
    
    for model_id in ["amazon.nova-reel-v1:0", "amazon.nova-reel-v1:1"]:
        print(f"\n   Testing {model_id}...")
        try:
            response = bedrock_runtime.start_async_invoke(
                modelId=model_id,
                modelInput=json.dumps({
                    "taskType": "TEXT_VIDEO",
                    "textToVideoParams": {
                        "text": "A rotating product"
                    },
                    "videoGenerationConfig": {
                        "durationSeconds": 6,
                        "fps": 24,
                        "dimension": "1280x720"
                    }
                }),
                outputDataConfig={
                    "s3OutputDataConfig": {
                        "s3Uri": "s3://test-videos-of-bedrock/test/"
                    }
                }
            )
            print(f"   ✅ Async invocation started with {model_id}!")
            print(f"   Invocation ARN: {response.get('invocationArn')}")
            break
        except Exception as e:
            print(f"   ❌ {str(e)[:150]}")

except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Check IAM Permissions
print("\n5️⃣  Checking IAM Permissions...")
try:
    sts = boto3.client('sts')
    identity = sts.get_caller_identity()
    print(f"✅ AWS Account: {identity['Account']}")
    print(f"✅ ARN: {identity['Arn']}")
    
    iam = boto3.client('iam', region_name=REGION)
    # Note: This might fail if you don't have IAM permissions
    print("\n   Checking attached policies...")
    # This would require parsing the ARN and checking policies
    
except Exception as e:
    print(f"⚠️  Cannot check IAM: {e}")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
print("""
If all tests failed, Nova Reel is likely:
1. Not available in your AWS account yet (requires opt-in/early access)
2. Not available in us-east-1 region for your account
3. Requires specific IAM permissions you don't have

SOLUTIONS:
- Check AWS Console → Bedrock → Model access to enable Nova Reel
- Try region us-west-2 or eu-west-1
- Contact AWS support for Nova Reel access
- Use alternative: AWS MediaConvert or third-party APIs (Runway, Pika)
""")
print("=" * 80)
