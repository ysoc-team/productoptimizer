"""
Quick test for WordPress connection endpoint

Tests the /wordpress/connect endpoint with your credentials
"""

import requests
import json

# Your WordPress credentials from Readme.md
STORE_URL = "http://localhost:8080"
CONSUMER_KEY = "ck_0811e11e00e97e70312db9db4b69043b98873f70"
CONSUMER_SECRET = "cs_d584b5779a910614971dbeec806685a7d26a38cd"

# API endpoint
API_URL = "http://localhost:8000/wordpress/connect"

def test_connection():
    print("🧪 Testing WordPress Connection")
    print("=" * 60)
    print(f"Store URL: {STORE_URL}")
    print(f"API Endpoint: {API_URL}")
    print("=" * 60)
    
    # Prepare request
    payload = {
        "store_url": STORE_URL,
        "consumer_key": CONSUMER_KEY,
        "consumer_secret": CONSUMER_SECRET
    }
    
    print("\n📤 Sending connection request...")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            API_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"\n📥 Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            result = response.json()
            print(f"\n📊 Response Body:")
            print(json.dumps(result, indent=2))
            
            if response.status_code == 200:
                print("\n✅ SUCCESS! WordPress connected!")
            else:
                print(f"\n❌ FAILED! Status: {response.status_code}")
                print(f"Message: {result.get('message', 'No message')}")
        except:
            print(f"\n⚠️ Non-JSON response:")
            print(response.text)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error!")
        print("Make sure the API is running on http://localhost:8000")
        print("Run: python api.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    test_connection()
