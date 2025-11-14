"""
Quick fix for api.py to use WordPress Application Password
"""

import re

with open('api.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the authentication section
old_auth = '''consumer_key = wp_connector.wcapi.consumer_key
        consumer_secret = wp_connector.wcapi.consumer_secret
        
        # WordPress REST API media endpoint
        media_url = f"{wp_url}/wp-json/wp/v2/media"
        
        print(f"\\n📤 STEP 1: Uploading to WordPress Media Library")
        print(f"   URL: {media_url}")
        print(f"   Using consumer credentials for authentication")'''

new_auth = '''# WordPress REST API requires APPLICATION PASSWORD, not consumer key/secret
        wp_username = os.environ.get('WP_USERNAME', 'admin')
        wp_app_password = os.environ.get('WP_APP_PASSWORD', '')
        
        if not wp_app_password:
            print(f"\\n⚠️  WP_APP_PASSWORD not set! Read WORDPRESS_APP_PASSWORD_SETUP.md")
            return jsonify({
                'status': 'error',
                'message': 'WordPress Application Password not configured. See WORDPRESS_APP_PASSWORD_SETUP.md',
                'local_path': local_image_path
            }), 400
        
        # WordPress REST API media endpoint
        media_url = f"{wp_url}/wp-json/wp/v2/media"
        
        print(f"\\n📤 STEP 1: Uploading to WordPress Media Library")
        print(f"   URL: {media_url}")
        print(f"   Username: {wp_username}")
        print(f"   Using Application Password authentication")'''

# Replace
content = content.replace(old_auth, new_auth)

# Also update the auth in the requests.post call
old_request = '''response = requests.post(
                media_url,
                headers=headers,
                auth=HTTPBasicAuth(consumer_key, consumer_secret),'''

new_request = '''response = requests.post(
                media_url,
                headers=headers,
                auth=HTTPBasicAuth(wp_username, wp_app_password),'''

content = content.replace(old_request, new_request)

# Write back
with open('api.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Updated api.py to use WordPress Application Password")
print("\n📖 Next steps:")
print("1. Read WORDPRESS_APP_PASSWORD_SETUP.md for instructions")
print("2. Create Application Password in WordPress Admin")
print("3. Set environment variables:")
print("   $env:WP_USERNAME = 'admin'")
print("   $env:WP_APP_PASSWORD = 'your-password-here'")
print("4. Restart Flask backend")
