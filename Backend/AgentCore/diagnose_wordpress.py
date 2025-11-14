"""
WordPress Diagnostic Script

Checks WordPress and WooCommerce installation status
"""

import requests

WORDPRESS_URL = "http://localhost:8080"

def check_wordpress():
    print("🔍 WordPress Diagnostic Check")
    print("=" * 60)
    
    # Test 1: Check if WordPress is running
    print("\n1️⃣ Testing WordPress Homepage...")
    try:
        response = requests.get(WORDPRESS_URL, timeout=5)
        if response.status_code == 200:
            print(f"   ✅ WordPress is running (Status: {response.status_code})")
            if "wp-content" in response.text or "WordPress" in response.text:
                print("   ✅ WordPress content detected")
        else:
            print(f"   ⚠️ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Cannot connect to WordPress: {e}")
        print("   → Make sure Docker container is running: docker ps")
        return
    
    # Test 2: Check REST API root
    print("\n2️⃣ Testing REST API Root...")
    try:
        response = requests.get(f"{WORDPRESS_URL}/wp-json/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ REST API is accessible (Status: {response.status_code})")
            print(f"   Site Name: {data.get('name', 'Unknown')}")
            
            namespaces = data.get('namespaces', [])
            print(f"\n   Available Namespaces:")
            for ns in namespaces:
                print(f"      - {ns}")
            
            # Check for WooCommerce
            if 'wc/v3' in namespaces or 'wc/v2' in namespaces:
                print("\n   ✅ WooCommerce REST API detected!")
            else:
                print("\n   ❌ WooCommerce REST API NOT found")
                print("   → Install WooCommerce plugin in WordPress admin")
        elif response.status_code == 404:
            print(f"   ❌ REST API not found (404)")
            print("   → Fix permalinks: Settings → Permalinks → Post name → Save")
        else:
            print(f"   ⚠️ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Cannot access REST API: {e}")
    
    # Test 3: Check WooCommerce API
    print("\n3️⃣ Testing WooCommerce API...")
    try:
        response = requests.get(f"{WORDPRESS_URL}/wp-json/wc/v3/", timeout=5)
        if response.status_code == 200:
            print(f"   ✅ WooCommerce API accessible (Status: {response.status_code})")
        elif response.status_code == 401:
            print(f"   ✅ WooCommerce API exists (401 = needs authentication)")
            print("   → This is good! Generate API keys in WooCommerce settings")
        elif response.status_code == 404:
            print(f"   ❌ WooCommerce API not found (404)")
            print("   → Install WooCommerce plugin")
        else:
            print(f"   ⚠️ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Cannot access WooCommerce API: {e}")
    
    # Test 4: Check system status endpoint
    print("\n4️⃣ Testing System Status Endpoint...")
    try:
        response = requests.get(f"{WORDPRESS_URL}/wp-json/wc/v3/system_status", timeout=5)
        if response.status_code == 200:
            print(f"   ✅ System status accessible (Status: {response.status_code})")
        elif response.status_code == 401:
            print(f"   ✅ Endpoint exists (401 = needs authentication)")
            print("   → Generate API keys and test with authentication")
        elif response.status_code == 404:
            print(f"   ❌ Endpoint not found (404)")
            print("   → WooCommerce may not be properly installed")
        else:
            print(f"   ⚠️ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Cannot access system status: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 DIAGNOSIS SUMMARY")
    print("=" * 60)
    
    print("\n✅ WORKING:")
    print("   - Check above for green checkmarks")
    
    print("\n❌ NEEDS ATTENTION:")
    print("   - Check above for red X marks")
    
    print("\n🔧 NEXT STEPS:")
    print("\n1. If REST API shows 404:")
    print("   → Go to: http://localhost:8080/wp-admin")
    print("   → Settings → Permalinks → Select 'Post name' → Save")
    
    print("\n2. If WooCommerce not found:")
    print("   → Go to: http://localhost:8080/wp-admin")
    print("   → Plugins → Add New → Search 'WooCommerce' → Install → Activate")
    
    print("\n3. If getting 401 errors:")
    print("   → Go to: http://localhost:8080/wp-admin")
    print("   → WooCommerce → Settings → Advanced → REST API")
    print("   → Add Key → Set Read/Write → Copy keys")
    
    print("\n4. After fixing:")
    print("   → Run: python test_wordpress_connection.py")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    check_wordpress()
