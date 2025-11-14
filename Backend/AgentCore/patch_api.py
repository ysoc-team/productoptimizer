"""
Patch script to fix WordPress image upload in api.py
This replaces the wordpress_add_product_image() function with the XML-RPC version
"""

import re
import os

# Read the current api.py file
api_file_path = os.path.join(os.path.dirname(__file__), 'api.py')

with open(api_file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# The new function implementation
new_function = '''
@app.route('/wordpress/add-product-image', methods=['POST'])
def wordpress_add_product_image():
    """Add an enhanced image to WordPress product using XML-RPC upload"""
    global wp_connector
    
    if not wp_connector:
        return jsonify({
            'status': 'error',
            'message': 'WordPress not connected. Please connect first.'
        }), 400
    
    try:
        # Import the helper module
        from wordpress_image_uploader import upload_base64_image_to_wordpress
        
        data = request.json
        product_id = data.get('product_id')
        image_base64 = data.get('image_base64')
        image_name = data.get('image_name', f'titan_enhanced_{uuid.uuid4().hex[:8]}.png')
        
        if not product_id or not image_base64:
            return jsonify({
                'status': 'error',
                'message': 'product_id and image_base64 are required'
            }), 400
        
        print(f"\\n{'='*60}")
        print(f"📤 UPLOADING ENHANCED IMAGE TO WORDPRESS")
        print(f"{'='*60}")
        
        # Save to local backup
        output_dir = os.path.join(os.path.dirname(__file__), 'output_images')
        os.makedirs(output_dir, exist_ok=True)
        local_image_path = os.path.join(output_dir, image_name)
        
        # Decode and save locally
        if 'base64,' in image_base64:
            clean_base64 = image_base64.split('base64,')[1]
        else:
            clean_base64 = image_base64
            
        image_data = base64.b64decode(clean_base64)
        with open(local_image_path, 'wb') as f:
            f.write(image_data)
        
        print(f"💾 Saved backup to: {local_image_path}")
        
        # Get WordPress credentials
        wp_url = wp_connector.wcapi.url.rstrip('/')
        wp_username = os.environ.get('WP_USERNAME', 'admin')
        wp_password = os.environ.get('WP_PASSWORD', 'admin')
        
        print(f"\\n📤 STEP 1: Uploading to WordPress Media Library")
        print(f"   URL: {wp_url}/xmlrpc.php")
        print(f"   Username: {wp_username}")
        
        try:
            # STEP 1: Upload to WordPress using XML-RPC
            upload_result = upload_base64_image_to_wordpress(
                wp_url, wp_username, wp_password, image_base64, image_name
            )
            
            image_url = upload_result['url']
            media_id = upload_result['id']
            
            print(f"✅ Image uploaded!")
            print(f"   Media ID: {media_id}")
            print(f"   URL: {image_url}")
            
            print(f"\\n📦 STEP 2: Adding image to product {product_id}")
            
            # STEP 2: Add image to product
            product_result = wp_connector.get_product(product_id)
            if product_result['status'] != 'success':
                return jsonify({
                    'status': 'partial_success',
                    'message': 'Image uploaded but failed to retrieve product',
                    'image_url': image_url,
                    'media_id': media_id
                }), 200
            
            product = product_result['product']
            current_images = product.get('images', [])
            
            # Create new image entry
            new_image = {
                'src': image_url,
                'name': image_name,
                'alt': f'AI-enhanced image for {product["name"]}'
            }
            
            # Append to existing images
            updated_images = current_images + [new_image]
            
            print(f"🔄 Updating product ({len(current_images)} → {len(updated_images)} images)...")
            
            # Update product
            update_result = wp_connector.update_product(product_id, {
                'images': updated_images
            })
            
            if update_result['status'] == 'success':
                print(f"✅ SUCCESS! Product updated")
                print(f"{'='*60}\\n")
                
                return jsonify({
                    'status': 'success',
                    'message': 'Image uploaded and added to product successfully',
                    'image_url': image_url,
                    'media_id': media_id,
                    'local_path': local_image_path,
                    'total_images': len(updated_images)
                })
            else:
                return jsonify({
                    'status': 'partial_success',
                    'message': 'Image uploaded but failed to add to product',
                    'image_url': image_url,
                    'media_id': media_id,
                    'error': update_result.get('message')
                })
                
        except Exception as xmlrpc_error:
            print(f"\\n❌ XML-RPC Error: {str(xmlrpc_error)}")
            
            return jsonify({
                'status': 'error',
                'message': 'Failed to upload image to WordPress',
                'error': str(xmlrpc_error),
                'local_path': local_image_path,
                'instructions': [
                    'Image saved locally for manual upload',
                    'Go to WordPress Admin → Media → Add New',
                    f'Upload from: {local_image_path}',
                    'Then add to product gallery manually'
                ],
                'note': 'Set WP_USERNAME and WP_PASSWORD environment variables'
            }), 400
            
    except Exception as e:
        print(f"\\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'Failed to add image: {str(e)}'
        }), 500
'''

# Find and replace the function
# Pattern to match the entire function from @app.route to the next @app.route
pattern = r'@app\.route\(\'/wordpress/add-product-image\'[^@]*?(?=@app\.route)'

# Replace the function
new_content = re.sub(pattern, new_function.strip() + '\n\n', content, flags=re.DOTALL)

# Backup the original file
backup_path = api_file_path + '.backup'
with open(backup_path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"✅ Created backup: {backup_path}")

# Write the patched file
with open(api_file_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print(f"✅ Patched {api_file_path}")
print(f"\nℹ️  The wordpress_add_product_image() function has been updated to use XML-RPC")
print(f"\nNext steps:")
print(f"1. Set environment variables:")
print(f"   $env:WP_USERNAME = 'admin'")
print(f"   $env:WP_PASSWORD = 'admin'")
print(f"2. Restart the Flask backend")
print(f"3. Test the image enhancement feature")
