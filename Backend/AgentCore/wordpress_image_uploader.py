"""
WordPress Image Uploader using XML-RPC
Based on: https://stackoverflow.com/questions/36551600/how-to-upload-a-picture-to-woocommerce-with-python-django-post-request
"""

import base64
import os
from wordpress_xmlrpc import Client
from wordpress_xmlrpc.compat import xmlrpc_client
from wordpress_xmlrpc.methods import media


def upload_image_to_wordpress(wp_url, wp_username, wp_password, image_data, image_name):
    """
    Upload an image to WordPress Media Library using XML-RPC
    
    Args:
        wp_url: WordPress site URL (e.g., 'http://localhost:8080')
        wp_username: WordPress admin username
        wp_password: WordPress admin password
        image_data: Binary image data (bytes)
        image_name: Filename for the image (e.g., 'product.png')
    
    Returns:
        dict: {'id': media_id, 'url': image_url, 'file': filename, 'type': mime_type}
    
    Raises:
        Exception: If upload fails
    """
    
    # Construct XML-RPC endpoint
    xmlrpc_url = f"{wp_url.rstrip('/')}/xmlrpc.php"
    
    print(f"🔗 Connecting to WordPress XML-RPC: {xmlrpc_url}")
    print(f"👤 Using username: {wp_username}")
    
    # Create XML-RPC client
    client = Client(xmlrpc_url, wp_username, wp_password)
    
    # Prepare media upload data
    media_data = {
        'name': image_name,
        'type': 'image/png',  # MIME type
    }
    
    # Encode image as binary for XML-RPC
    media_data['bits'] = xmlrpc_client.Binary(image_data)
    
    print(f"📤 Uploading image to WordPress ({len(image_data)} bytes)...")
    
    # Upload the file
    response = client.call(media.UploadFile(media_data))
    
    # Response format: {'id': 123, 'file': 'image.png', 'url': 'http://...', 'type': 'image/png'}
    print(f"✅ Image uploaded successfully!")
    print(f"   Media ID: {response['id']}")
    print(f"   URL: {response['url']}")
    
    return response


def upload_base64_image_to_wordpress(wp_url, wp_username, wp_password, image_base64, image_name):
    """
    Upload a base64-encoded image to WordPress
    
    Args:
        wp_url: WordPress site URL
        wp_username: WordPress admin username
        wp_password: WordPress admin password
        image_base64: Base64-encoded image string (with or without data URL prefix)
        image_name: Filename for the image
    
    Returns:
        dict: {'id': media_id, 'url': image_url, 'file': filename, 'type': mime_type}
    """
    
    # Remove data URL prefix if present
    if 'base64,' in image_base64:
        image_base64 = image_base64.split('base64,')[1]
    
    # Decode base64 to binary
    image_data = base64.b64decode(image_base64)
    
    # Upload using binary method
    return upload_image_to_wordpress(wp_url, wp_username, wp_password, image_data, image_name)


if __name__ == '__main__':
    # Test the uploader
    import sys
    
    if len(sys.argv) < 5:
        print("Usage: python wordpress_image_uploader.py <wp_url> <username> <password> <image_path>")
        print("Example: python wordpress_image_uploader.py http://localhost:8080 admin admin test.png")
        sys.exit(1)
    
    wp_url = sys.argv[1]
    username = sys.argv[2]
    password = sys.argv[3]
    image_path = sys.argv[4]
    
    # Read image file
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # Get filename
    image_name = os.path.basename(image_path)
    
    # Upload
    try:
        result = upload_image_to_wordpress(wp_url, username, password, image_data, image_name)
        print(f"\n✅ SUCCESS!")
        print(f"   Image URL: {result['url']}")
        print(f"   Media ID: {result['id']}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
