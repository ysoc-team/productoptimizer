"""
Test WooCommerce REST API Connection

Prerequisites:
1. WordPress running on http://localhost:8080
2. WooCommerce plugin installed and activated
3. REST API keys generated

Usage:
    python test_woocommerce_connection.py
"""

from woocommerce import API
import json

# WooCommerce API Configuration
STORE_URL = "http://localhost:8080"
CONSUMER_KEY = "ck_your_consumer_key_here"  # Replace with your actual key
CONSUMER_SECRET = "cs_your_consumer_secret_here"  # Replace with your actual secret

def test_connection():
    """Test connection to WooCommerce REST API"""
    
    print("🛍️ Testing WooCommerce Connection")
    print("=" * 60)
    print(f"Store URL: {STORE_URL}")
    print("=" * 60)
    
    try:
        # Initialize WooCommerce API client
        wcapi = API(
            url=STORE_URL,
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            version="wc/v3",
            timeout=10
        )
        
        print("\n🔌 Connecting to WooCommerce...")
        
        # Test 1: Fetch system status
        print("\n📊 Test 1: System Status")
        response = wcapi.get("system_status")
        if response.status_code == 200:
            print("   ✅ System status retrieved successfully")
        else:
            print(f"   ❌ Failed: {response.status_code}")
            return False
        
        # Test 2: Fetch products
        print("\n📦 Test 2: Fetch Products")
        response = wcapi.get("products", params={"per_page": 5})
        if response.status_code == 200:
            products = response.json()
            print(f"   ✅ Found {len(products)} products")
            
            if products:
                print("\n   Products:")
                for product in products:
                    print(f"   - ID: {product['id']} | {product['name']} | ${product['price']}")
            else:
                print("   ℹ️ No products found. Create some products first!")
        else:
            print(f"   ❌ Failed: {response.status_code}")
            return False
        
        # Test 3: Create a test product
        print("\n➕ Test 3: Create Test Product")
        test_product = {
            "name": "Test Product - Amazon Optimizer",
            "type": "simple",
            "regular_price": "29.99",
            "description": "This is a test product created by Amazon Product Optimizer",
            "short_description": "Test product for integration",
            "categories": [{"name": "Electronics"}],
            "images": [
                {
                    "src": "https://via.placeholder.com/800x600.png?text=Test+Product"
                }
            ]
        }
        
        response = wcapi.post("products", test_product)
        if response.status_code == 201:
            created_product = response.json()
            print(f"   ✅ Test product created successfully!")
            print(f"   Product ID: {created_product['id']}")
            print(f"   Product URL: {created_product['permalink']}")
            return created_product['id']
        else:
            print(f"   ⚠️ Could not create product: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
        
    except Exception as e:
        print(f"\n❌ Connection Error: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure WordPress is running: http://localhost:8080")
        print("2. Install WooCommerce plugin")
        print("3. Generate REST API keys in WooCommerce → Settings → Advanced → REST API")
        print("4. Update CONSUMER_KEY and CONSUMER_SECRET in this script")
        return False

def cleanup_test_product(product_id):
    """Delete the test product"""
    if not product_id:
        return
    
    print(f"\n🗑️ Cleaning up test product (ID: {product_id})")
    
    try:
        wcapi = API(
            url=STORE_URL,
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            version="wc/v3"
        )
        
        response = wcapi.delete(f"products/{product_id}", params={"force": True})
        if response.status_code == 200:
            print("   ✅ Test product deleted")
        else:
            print(f"   ⚠️ Could not delete: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

def main():
    """Main test function"""
    print("\n" + "="*60)
    print("WooCommerce REST API Connection Test")
    print("="*60 + "\n")
    
    # Check if API keys are configured
    if "your_consumer_key" in CONSUMER_KEY:
        print("❌ API Keys Not Configured!")
        print("\nPlease follow these steps:")
        print("1. Go to http://localhost:8080/wp-admin")
        print("2. Navigate to: WooCommerce → Settings → Advanced → REST API")
        print("3. Click 'Add Key'")
        print("4. Description: 'Product Optimizer'")
        print("5. User: Select admin user")
        print("6. Permissions: Read/Write")
        print("7. Click 'Generate API Key'")
        print("8. Copy the Consumer Key and Consumer Secret")
        print("9. Update this script with your keys")
        print("\nThen run this script again!")
        return
    
    # Test connection
    product_id = test_connection()
    
    # Optional: Cleanup
    if product_id:
        cleanup = input("\n🤔 Delete the test product? (y/n): ")
        if cleanup.lower() == 'y':
            cleanup_test_product(product_id)
    
    print("\n" + "="*60)
    if product_id:
        print("✅ All tests passed! WooCommerce integration ready!")
        print("\nNext steps:")
        print("1. Add WooCommerce integration to your backend")
        print("2. Create frontend UI for WordPress products")
        print("3. Start optimizing your store products!")
    else:
        print("❌ Tests failed. Check the troubleshooting steps above.")
    print("="*60 + "\n")

if __name__ == "__main__":
    # First, check if woocommerce package is installed
    try:
        import woocommerce
        main()
    except ImportError:
        print("\n❌ WooCommerce Python package not installed!")
        print("\nInstall it with:")
        print("   pip install woocommerce")
        print("\nThen run this script again.")
