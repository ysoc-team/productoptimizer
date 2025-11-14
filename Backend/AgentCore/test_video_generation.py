"""
Test Script for Video Generation Feature

This script tests the image-to-video generation using AWS Bedrock Nova Reel.

Prerequisites:
1. AWS credentials configured
2. Flask API running (python api.py)
3. A transformed image available in output_images/

Usage:
    python test_video_generation.py
"""

import requests
import json
import os
import sys

# API endpoint
API_URL = "http://localhost:8000/generate-video"

def test_video_generation():
    """Test the video generation endpoint"""
    
    print("🎬 Testing Video Generation Feature")
    print("=" * 50)
    
    # Check if there are any transformed images available
    output_dir = "output_images"
    if not os.path.exists(output_dir):
        print(f"❌ Error: {output_dir} directory not found")
        print("   Please run image transformation first!")
        return False
    
    # Get the first available image
    images = [f for f in os.listdir(output_dir) if f.endswith('.png')]
    if not images:
        print(f"❌ Error: No images found in {output_dir}")
        print("   Please generate an image first using image_transformer")
        return False
    
    # Use the first image
    test_image = os.path.join(output_dir, images[0])
    print(f"📸 Using test image: {test_image}")
    
    # Prepare request
    request_data = {
        "image_path": test_image,
        "prompt": "Professional product showcase with smooth camera movement and studio lighting",
        "duration": 6
    }
    
    print(f"\n🚀 Sending request to {API_URL}")
    print(f"   Prompt: {request_data['prompt']}")
    print(f"   Duration: {request_data['duration']}s")
    print(f"\n⏳ Generating video... (this may take 30-60 seconds)")
    
    try:
        # Make API request
        response = requests.post(
            API_URL,
            json=request_data,
            timeout=120  # 2 minutes timeout
        )
        
        # Check response
        if response.status_code == 200:
            result = response.json()
            
            if result.get('status') == 'success':
                print(f"\n✅ Video Generation Successful!")
                print(f"   Video Path: {result.get('video_path')}")
                print(f"   Model Used: {result.get('model_used')}")
                print(f"   Duration: {result.get('duration_seconds')}s")
                print(f"   Dimension: {result.get('configuration', {}).get('dimension')}")
                print(f"   FPS: {result.get('configuration', {}).get('fps')}")
                print(f"   Format: {result.get('configuration', {}).get('format')}")
                
                # Check if video file exists
                video_path = result.get('video_path')
                if video_path and os.path.exists(video_path):
                    file_size = os.path.getsize(video_path) / (1024 * 1024)  # MB
                    print(f"   File Size: {file_size:.2f} MB")
                    print(f"\n🎉 Video saved successfully: {video_path}")
                else:
                    print(f"\n⚠️ Warning: Video file not found at {video_path}")
                
                return True
            else:
                print(f"\n❌ Video Generation Failed")
                print(f"   Status: {result.get('status')}")
                print(f"   Message: {result.get('message')}")
                print(f"   Error Type: {result.get('error_type')}")
                return False
        else:
            print(f"\n❌ API Request Failed")
            print(f"   Status Code: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"\n❌ Request Timeout")
        print(f"   Video generation takes 30-60 seconds")
        print(f"   The API might still be processing, check output_videos/ folder")
        return False
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Connection Error")
        print(f"   Make sure the Flask API is running:")
        print(f"   python api.py")
        return False
    
    except Exception as e:
        print(f"\n❌ Unexpected Error: {str(e)}")
        return False

def main():
    """Main test function"""
    print("\n" + "="*50)
    print("AWS Bedrock Nova Reel - Video Generation Test")
    print("="*50 + "\n")
    
    # Test video generation
    success = test_video_generation()
    
    print("\n" + "="*50)
    if success:
        print("✅ All tests passed!")
        print("\nNext Steps:")
        print("1. Check the generated video in output_videos/")
        print("2. Integrate video player in frontend")
        print("3. Test with different prompts")
    else:
        print("❌ Tests failed")
        print("\nTroubleshooting:")
        print("1. Make sure Flask API is running (python api.py)")
        print("2. Check AWS credentials are configured")
        print("3. Verify Nova Reel is available in your region")
        print("4. Check that image file exists in output_images/")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()


