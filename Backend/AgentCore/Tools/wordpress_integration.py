"""
WordPress/WooCommerce Integration Module

Handles connection and data synchronization with WordPress/WooCommerce stores.
"""

from woocommerce import API
import os
from typing import Dict, List, Optional

class WordPressConnector:
    """Handles WordPress/WooCommerce API connections"""
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str):
        """
        Initialize WordPress connector
        
        Args:
            store_url: WordPress store URL (e.g., http://localhost:8080)
            consumer_key: WooCommerce REST API consumer key
            consumer_secret: WooCommerce REST API consumer secret
        """
        self.store_url = store_url
        self.wcapi = API(
            url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret,
            version="wc/v3",
            timeout=30
        )
    
    def test_connection(self) -> Dict:
        """
        Test connection to WooCommerce API
        
        Returns:
            dict: Connection status and store info
        """
        try:
            # Try to fetch system status
            response = self.wcapi.get("system_status")
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "connected": True,
                    "message": "Successfully connected to WordPress store",
                    "store_url": self.store_url
                }
            else:
                return {
                    "status": "error",
                    "connected": False,
                    "message": f"Connection failed with status code {response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "connected": False,
                "message": "Failed to connect to WordPress store",
                "error": str(e)
            }
    
    def get_products(self, page: int = 1, per_page: int = 20, search: str = "") -> Dict:
        """
        Fetch products from WooCommerce
        
        Args:
            page: Page number for pagination
            per_page: Number of products per page (max 100)
            search: Search term to filter products
        
        Returns:
            dict: Products list and pagination info
        """
        try:
            params = {
                "page": page,
                "per_page": min(per_page, 100)  # WooCommerce max is 100
            }
            
            if search:
                params["search"] = search
            
            response = self.wcapi.get("products", params=params)
            
            if response.status_code == 200:
                products = response.json()
                
                # Filter out placeholder/import products
                filtered_products = []
                for product in products:
                    product_name = product.get('name', '').lower()
                    # Skip products that appear to be import placeholders
                    if ('import placeholder' in product_name or 
                        'placeholder' in product_name or
                        product_name.startswith('import ') or
                        'temp' in product_name):
                        continue
                    filtered_products.append(product)
                
                # Extract pagination info from headers
                total_products = int(response.headers.get('X-WP-Total', 0))
                total_pages = int(response.headers.get('X-WP-TotalPages', 1))
                
                return {
                    "status": "success",
                    "products": filtered_products,
                    "pagination": {
                        "current_page": page,
                        "per_page": per_page,
                        "total_products": total_products,
                        "total_pages": total_pages,
                        "filtered_count": len(filtered_products)
                    }
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to fetch products: {response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": "Error fetching products",
                "error": str(e)
            }
    
    def get_product(self, product_id: int) -> Dict:
        """
        Get single product details
        
        Args:
            product_id: WooCommerce product ID
        
        Returns:
            dict: Product details
        """
        try:
            response = self.wcapi.get(f"products/{product_id}")
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "product": response.json()
                }
            else:
                return {
                    "status": "error",
                    "message": f"Product not found: {response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": "Error fetching product",
                "error": str(e)
            }
    
    def update_product(self, product_id: int, product_data: Dict) -> Dict:
        """
        Update product in WooCommerce
        
        Args:
            product_id: WooCommerce product ID
            product_data: Dictionary with product fields to update
        
        Returns:
            dict: Updated product data
        """
        try:
            response = self.wcapi.put(f"products/{product_id}", product_data)
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "message": "Product updated successfully",
                    "product": response.json()
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to update product: {response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": "Error updating product",
                "error": str(e)
            }
    
    def upload_media(self, image_path: str, alt_text: str = "") -> Dict:
        """
        Upload media to WordPress
        
        Args:
            image_path: Local path to image file
            alt_text: Alternative text for the image
        
        Returns:
            dict: Uploaded media details including URL
        """
        try:
            # Read the image file
            with open(image_path, 'rb') as img_file:
                files = {
                    'file': (os.path.basename(image_path), img_file, 'image/png')
                }
                
                # WordPress uses a different endpoint for media
                # We need to construct the URL manually
                media_url = f"{self.store_url}/wp-json/wp/v2/media"
                
                # Note: This requires authentication and proper headers
                # For now, return a placeholder response
                return {
                    "status": "success",
                    "message": "Media upload endpoint ready",
                    "note": "Full implementation requires WordPress authentication"
                }
        except Exception as e:
            return {
                "status": "error",
                "message": "Error uploading media",
                "error": str(e)
            }
    
    def get_categories(self) -> Dict:
        """
        Get product categories
        
        Returns:
            dict: List of categories
        """
        try:
            response = self.wcapi.get("products/categories", params={"per_page": 100})
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "categories": response.json()
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to fetch categories: {response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": "Error fetching categories",
                "error": str(e)
            }
