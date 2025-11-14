"""
WooCommerce Chat Agent
AI-powered conversational agent that can answer questions about WooCommerce store data.
Uses Claude's function calling to dynamically query WooCommerce APIs.
"""

import json
import boto3
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from .wordpress_integration import WordPressConnector
from .background_replacer import BackgroundReplacer


class WooCommerceChatAgent:
    """
    Intelligent chat agent that answers questions about WooCommerce store data.
    Uses Claude AI with function calling to dynamically fetch and analyze store data.
    """
    
    def __init__(self, wp_connector: WordPressConnector):
        """
        Initialize the WooCommerce Chat Agent
        
        Args:
            wp_connector: Initialized WordPressConnector instance
        """
        self.wp_connector = wp_connector
        self.background_replacer = BackgroundReplacer()
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name='us-west-2'
        )
        # Use Claude Sonnet 4.5 inference profile ARN for us-west-2
        self.model_id = 'us.anthropic.claude-sonnet-4-5-20250929-v1:0'
        self.conversation_history = []
    
    def sanitize_response(self, response_text: str) -> str:
        """
        Sanitize and beautify AI response for better readability
        Removes unwanted characters, formats text properly
        """
        if not response_text:
            return ""
        
        # Remove excessive asterisks and special markdown characters
        text = response_text.replace('**', '')
        text = text.replace('***', '')
        
        # Clean up bullet points - convert markdown bullets to consistent format
        text = re.sub(r'^\s*[\*\-\•]\s+', '• ', text, flags=re.MULTILINE)
        
        # Clean up numbered lists
        text = re.sub(r'^\s*(\d+)\.\s+', r'\1. ', text, flags=re.MULTILINE)
        
        # Remove excessive line breaks (more than 2 consecutive)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Clean up currency formatting - ensure consistent format
        text = re.sub(r'\$\s*(\d)', r'$\1', text)
        
        # Remove any remaining markdown heading symbols
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        
        # Clean up quotation marks
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace(''', "'").replace(''', "'")
        
        # Remove HTML tags if any leaked through
        text = re.sub(r'<[^>]+>', '', text)
        
        # Clean up excessive spaces
        text = re.sub(r' {2,}', ' ', text)
        
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # Final cleanup - remove leading/trailing whitespace
        text = text.strip()
        
        return text
        
    def get_available_tools(self) -> List[Dict]:
        """
        Define the tools (functions) available to Claude for WooCommerce queries
        """
        return [
            {
                "name": "get_products",
                "description": "Fetch products from WooCommerce store. Use this to get product listings, search for specific products, filter by category, or get product details. Returns product data including id, name, price, stock, categories, images, etc.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "per_page": {
                            "type": "number",
                            "description": "Number of products to retrieve (max 100, default 10)"
                        },
                        "category": {
                            "type": "string",
                            "description": "Filter by category slug or name"
                        },
                        "search": {
                            "type": "string",
                            "description": "Search term to find products by name or description"
                        },
                        "orderby": {
                            "type": "string",
                            "description": "Sort products by: date, id, title, slug, price, popularity, rating",
                            "enum": ["date", "id", "title", "slug", "price", "popularity", "rating"]
                        },
                        "order": {
                            "type": "string",
                            "description": "Order direction: asc or desc",
                            "enum": ["asc", "desc"]
                        },
                        "status": {
                            "type": "string",
                            "description": "Product status: publish, draft, pending",
                            "enum": ["publish", "draft", "pending"]
                        },
                        "stock_status": {
                            "type": "string",
                            "description": "Stock status: instock, outofstock, onbackorder",
                            "enum": ["instock", "outofstock", "onbackorder"]
                        }
                    }
                }
            },
            {
                "name": "get_single_product",
                "description": "Get detailed information about a specific product by ID. Returns complete product data including all metadata, variations, attributes, etc.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "number",
                            "description": "The WooCommerce product ID"
                        }
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "get_orders",
                "description": "Fetch orders from WooCommerce store. Use this to get order history, sales data, revenue information, customer purchases, etc. Returns order details including date, total, status, customer info, line items.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "per_page": {
                            "type": "number",
                            "description": "Number of orders to retrieve (max 100, default 10)"
                        },
                        "status": {
                            "type": "string",
                            "description": "Order status: pending, processing, on-hold, completed, cancelled, refunded, failed",
                            "enum": ["pending", "processing", "on-hold", "completed", "cancelled", "refunded", "failed", "any"]
                        },
                        "after": {
                            "type": "string",
                            "description": "Return orders created after this date (ISO 8601 format: YYYY-MM-DD)"
                        },
                        "before": {
                            "type": "string",
                            "description": "Return orders created before this date (ISO 8601 format: YYYY-MM-DD)"
                        },
                        "customer": {
                            "type": "number",
                            "description": "Filter by customer user ID"
                        }
                    }
                }
            },
            {
                "name": "get_categories",
                "description": "Get product categories from WooCommerce store. Returns category data including id, name, slug, count (number of products), parent category.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "per_page": {
                            "type": "number",
                            "description": "Number of categories to retrieve (default 100)"
                        },
                        "hide_empty": {
                            "type": "boolean",
                            "description": "Hide categories with no products (default false)"
                        }
                    }
                }
            },
            {
                "name": "get_customers",
                "description": "Fetch customer data from WooCommerce. Returns customer information including id, email, name, order count, total spent, registration date.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "per_page": {
                            "type": "number",
                            "description": "Number of customers to retrieve (max 100, default 10)"
                        },
                        "orderby": {
                            "type": "string",
                            "description": "Sort customers by: id, name, registered_date",
                            "enum": ["id", "name", "registered_date"]
                        },
                        "order": {
                            "type": "string",
                            "description": "Order direction: asc or desc",
                            "enum": ["asc", "desc"]
                        }
                    }
                }
            },
            {
                "name": "calculate_metrics",
                "description": "Calculate custom metrics and analytics from the data. Use this after fetching data to compute totals, averages, trends, comparisons, etc. This is a Python function that can process the data in any way needed.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "metric_type": {
                            "type": "string",
                            "description": "Type of metric to calculate: revenue_total, average_order_value, product_count, stock_value, top_products, low_stock_alert, sales_by_category",
                            "enum": ["revenue_total", "average_order_value", "product_count", "stock_value", "top_products", "low_stock_alert", "sales_by_category"]
                        },
                        "data": {
                            "type": "object",
                            "description": "The data to analyze (products, orders, etc.)"
                        },
                        "threshold": {
                            "type": "number",
                            "description": "Threshold value for alerts (e.g., stock level for low_stock_alert)"
                        }
                    },
                    "required": ["metric_type", "data"]
                }
            },
            {
                "name": "replace_background",
                "description": "AI-powered background removal and replacement for product images. Removes backgrounds automatically and composites products onto new backgrounds for professional e-commerce photos.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "subject_image_path": {
                            "type": "string",
                            "description": "Path to the product image that needs background replacement"
                        },
                        "background_image_path": {
                            "type": "string",
                            "description": "Path to the new background image"
                        },
                        "output_path": {
                            "type": "string",
                            "description": "Optional path to save the final image (default: auto-generated)"
                        },
                        "resize_background": {
                            "type": "boolean",
                            "description": "Whether to resize background to match subject dimensions (default: true)"
                        }
                    },
                    "required": ["subject_image_path", "background_image_path"]
                }
            },
            {
                "name": "remove_background",
                "description": "Remove background from an image using AI. Creates a transparent PNG with the subject isolated.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "image_path": {
                            "type": "string",
                            "description": "Path to the image to remove background from"
                        },
                        "output_path": {
                            "type": "string",
                            "description": "Optional path to save the transparent image (default: auto-generated)"
                        }
                    },
                    "required": ["image_path"]
                }
            }
        ]
    
    def execute_tool(self, tool_name: str, tool_input: Dict) -> Dict:
        """
        Execute a tool (function) call to fetch WooCommerce data
        
        Args:
            tool_name: Name of the tool to execute
            tool_input: Input parameters for the tool
            
        Returns:
            Dict with status and result/error
        """
        try:
            print(f"🔧 Executing tool: {tool_name}")
            print(f"   Input: {json.dumps(tool_input, indent=2)}")
            
            if tool_name == "get_products":
                return self._get_products(tool_input)
            
            elif tool_name == "get_single_product":
                return self._get_single_product(tool_input)
            
            elif tool_name == "get_orders":
                return self._get_orders(tool_input)
            
            elif tool_name == "get_categories":
                return self._get_categories(tool_input)
            
            elif tool_name == "get_customers":
                return self._get_customers(tool_input)
            
            elif tool_name == "calculate_metrics":
                return self._calculate_metrics(tool_input)
            
            elif tool_name == "replace_background":
                return self._replace_background(tool_input)
            
            elif tool_name == "remove_background":
                return self._remove_background(tool_input)
            
            else:
                return {
                    'status': 'error',
                    'error': f'Unknown tool: {tool_name}'
                }
                
        except Exception as e:
            print(f"❌ Tool execution error: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _get_products(self, params: Dict) -> Dict:
        """Fetch products from WooCommerce"""
        page = params.get('page', 1)
        per_page = params.get('per_page', 20)
        search = params.get('search', '')
        
        # Build query parameters for WooCommerce API
        query_params = {
            'page': page,
            'per_page': min(per_page, 100)
        }
        
        if search:
            query_params['search'] = search
        if 'orderby' in params:
            query_params['orderby'] = params['orderby']
        if 'order' in params:
            query_params['order'] = params['order']
        if 'status' in params:
            query_params['status'] = params['status']
        if 'category' in params:
            query_params['category'] = params['category']
        if 'stock_status' in params:
            query_params['stock_status'] = params['stock_status']
        
        # Use wcapi directly to have full control over parameters
        try:
            response = self.wp_connector.wcapi.get("products", params=query_params)
            
            if response.status_code == 200:
                products = response.json()
                
                # Apply additional client-side filters if needed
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
                
                # Apply stock_status filter if specified (client-side)
                if 'stock_status' in params:
                    stock_status = params['stock_status']
                    filtered_products = [p for p in filtered_products if p.get('stock_status') == stock_status]
                
                # Apply sorting if needed (client-side for complex sorts)
                if 'orderby' in params:
                    orderby = params['orderby']
                    reverse = params.get('order', 'desc') == 'desc'
                    
                    if orderby == 'price':
                        filtered_products.sort(key=lambda p: float(p.get('price', 0) or 0), reverse=reverse)
                    elif orderby == 'popularity':
                        filtered_products.sort(key=lambda p: int(p.get('total_sales', 0)), reverse=reverse)
                    elif orderby == 'rating':
                        filtered_products.sort(key=lambda p: float(p.get('average_rating', 0) or 0), reverse=reverse)
                    elif orderby == 'date':
                        filtered_products.sort(key=lambda p: p.get('date_created', ''), reverse=reverse)
                
                return {
                    'status': 'success',
                    'data': filtered_products,
                    'count': len(filtered_products),
                    'pagination': {
                        'current_page': page,
                        'per_page': per_page,
                        'total_products': int(response.headers.get('X-WP-Total', 0)),
                        'total_pages': int(response.headers.get('X-WP-TotalPages', 1))
                    }
                }
            else:
                return {
                    'status': 'error',
                    'error': f'Failed to fetch products: {response.status_code} - {response.text}'
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _get_single_product(self, params: Dict) -> Dict:
        """Get a single product by ID"""
        product_id = params.get('product_id')
        if not product_id:
            return {'status': 'error', 'error': 'product_id is required'}
        
        return self.wp_connector.get_product(product_id)
    
    def _get_orders(self, params: Dict) -> Dict:
        """Fetch orders from WooCommerce"""
        try:
            query_params = {
                'per_page': min(int(params.get('per_page', 10)), 100)
            }
            
            if 'status' in params:
                query_params['status'] = params['status']
            if 'after' in params:
                query_params['after'] = params['after'] + 'T00:00:00'
            if 'before' in params:
                query_params['before'] = params['before'] + 'T23:59:59'
            if 'customer' in params:
                query_params['customer'] = params['customer']
            
            # Use wcapi directly for orders
            response = self.wp_connector.wcapi.get("orders", params=query_params)
            
            if response.status_code == 200:
                orders = response.json()
                return {
                    'status': 'success',
                    'data': orders,
                    'count': len(orders)
                }
            else:
                return {
                    'status': 'error',
                    'error': f'Failed to fetch orders: {response.status_code}'
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _get_categories(self, params: Dict) -> Dict:
        """Fetch product categories"""
        return self.wp_connector.get_categories()
    
    def _get_customers(self, params: Dict) -> Dict:
        """Fetch customers from WooCommerce"""
        try:
            query_params = {
                'per_page': min(int(params.get('per_page', 10)), 100)
            }
            
            if 'orderby' in params:
                query_params['orderby'] = params['orderby']
            if 'order' in params:
                query_params['order'] = params['order']
            
            # Use wcapi directly for customers
            response = self.wp_connector.wcapi.get("customers", params=query_params)
            
            if response.status_code == 200:
                customers = response.json()
                return {
                    'status': 'success',
                    'data': customers,
                    'count': len(customers)
                }
            else:
                return {
                    'status': 'error',
                    'error': f'Failed to fetch customers: {response.status_code}'
                }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _calculate_metrics(self, params: Dict) -> Dict:
        """Calculate custom metrics from data"""
        metric_type = params.get('metric_type')
        data = params.get('data', {})
        threshold = params.get('threshold')
        
        try:
            if metric_type == 'revenue_total':
                orders = data.get('data', [])
                total = sum(float(order.get('total', 0)) for order in orders)
                return {
                    'status': 'success',
                    'metric': 'revenue_total',
                    'value': total,
                    'currency': orders[0].get('currency', 'USD') if orders else 'USD',
                    'order_count': len(orders)
                }
            
            elif metric_type == 'average_order_value':
                orders = data.get('data', [])
                if not orders:
                    return {'status': 'success', 'metric': 'average_order_value', 'value': 0}
                total = sum(float(order.get('total', 0)) for order in orders)
                avg = total / len(orders)
                return {
                    'status': 'success',
                    'metric': 'average_order_value',
                    'value': avg,
                    'currency': orders[0].get('currency', 'USD'),
                    'order_count': len(orders)
                }
            
            elif metric_type == 'product_count':
                products = data.get('data', [])
                return {
                    'status': 'success',
                    'metric': 'product_count',
                    'value': len(products)
                }
            
            elif metric_type == 'stock_value':
                products = data.get('data', [])
                total_value = sum(
                    float(p.get('price', 0)) * int(p.get('stock_quantity', 0))
                    for p in products
                    if p.get('manage_stock') and p.get('stock_quantity')
                )
                return {
                    'status': 'success',
                    'metric': 'stock_value',
                    'value': total_value,
                    'product_count': len(products)
                }
            
            elif metric_type == 'top_products':
                products = data.get('data', [])
                # Sort by total_sales if available
                sorted_products = sorted(
                    products,
                    key=lambda p: int(p.get('total_sales', 0)),
                    reverse=True
                )
                top_n = threshold or 5
                return {
                    'status': 'success',
                    'metric': 'top_products',
                    'products': sorted_products[:top_n]
                }
            
            elif metric_type == 'low_stock_alert':
                products = data.get('data', [])
                threshold_val = threshold or 5
                low_stock = [
                    p for p in products
                    if p.get('manage_stock') and 
                    int(p.get('stock_quantity', 0)) < threshold_val and
                    p.get('stock_status') == 'instock'
                ]
                return {
                    'status': 'success',
                    'metric': 'low_stock_alert',
                    'threshold': threshold_val,
                    'products': low_stock,
                    'count': len(low_stock)
                }
            
            elif metric_type == 'sales_by_category':
                orders = data.get('data', [])
                category_sales = {}
                
                for order in orders:
                    for item in order.get('line_items', []):
                        categories = item.get('categories', [])
                        for cat in categories:
                            cat_name = cat.get('name', 'Uncategorized')
                            if cat_name not in category_sales:
                                category_sales[cat_name] = {
                                    'revenue': 0,
                                    'quantity': 0
                                }
                            category_sales[cat_name]['revenue'] += float(item.get('total', 0))
                            category_sales[cat_name]['quantity'] += int(item.get('quantity', 0))
                
                return {
                    'status': 'success',
                    'metric': 'sales_by_category',
                    'data': category_sales
                }
            
            else:
                return {
                    'status': 'error',
                    'error': f'Unknown metric type: {metric_type}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': f'Error calculating metric: {str(e)}'
            }
    
    def _replace_background(self, params: Dict) -> Dict:
        """Replace background of an image"""
        subject_path = params.get('subject_image_path')
        background_path = params.get('background_image_path')
        output_path = params.get('output_path')
        resize_background = params.get('resize_background', True)
        
        if not subject_path or not background_path:
            return {'status': 'error', 'error': 'subject_image_path and background_image_path are required'}
        
        return self.background_replacer.replace_background(
            subject_path=subject_path,
            background_path=background_path,
            output_path=output_path,
            resize_background=resize_background
        )
    
    def _remove_background(self, params: Dict) -> Dict:
        """Remove background from an image"""
        image_path = params.get('image_path')
        output_path = params.get('output_path')
        
        if not image_path:
            return {'status': 'error', 'error': 'image_path is required'}
        
        return self.background_replacer.remove_background(
            image_path=image_path,
            output_path=output_path
        )
    
    def chat(self, user_message: str, conversation_id: Optional[str] = None) -> Dict:
        """
        Process a chat message and return AI response with WooCommerce data
        
        Args:
            user_message: The user's question/message
            conversation_id: Optional conversation ID for context continuity
            
        Returns:
            Dict with status, response, and metadata
        """
        try:
            print(f"\n💬 User: {user_message}")
            
            # Check if WordPress is connected
            if not self.wp_connector or not self.wp_connector.store_url:
                return {
                    'status': 'error',
                    'message': 'WooCommerce store not connected. Please connect your store first.',
                    'error_type': 'not_connected'
                }
            
            # Build conversation messages
            messages = [
                {
                    "role": "user",
                    "content": user_message
                }
            ]
            
            # System prompt to guide Claude's behavior
            system_prompt = f"""You are a helpful WooCommerce store assistant. You help store owners understand their WooCommerce data through natural conversation.

Store Information:
- Store URL: {self.wp_connector.store_url}
- Current date: {datetime.now().strftime('%Y-%m-%d')}

Your capabilities:
1. Fetch and analyze products (inventory, pricing, categories, stock levels)
2. Retrieve and analyze orders (sales data, revenue, customer purchases)
3. Get customer information (customer list, purchase history)
4. Analyze categories and product organization
5. Calculate metrics (revenue, averages, trends)
6. Process product images (remove backgrounds, replace backgrounds for professional photos)

Guidelines:
- Provide clear, actionable insights from the data
- Use natural, conversational language
- Format currency as $XX.XX
- Limit lists to top 10 items unless asked for more
- If data is limited or unclear, explain what you found
- Be concise but informative
- CRITICAL: After calling tools to get data, ALWAYS provide a final answer directly. Do NOT call additional tools unless absolutely necessary.
- For questions like "top products" or "best sellers", ONE call to get_products with appropriate sorting is usually sufficient.
- Do not call multiple tools in sequence unless each provides unique information needed for the answer.

Answer the user's question using the available tools. When you have the data you need, provide your final response."""

            # Call Claude with function calling
            response = self._call_claude_with_tools(messages, system_prompt)
            
            return response
            
        except Exception as e:
            import traceback
            print(f"❌ Chat error: {str(e)}")
            print(traceback.format_exc())
            return {
                'status': 'error',
                'message': f'Error processing chat: {str(e)}',
                'error_type': type(e).__name__
            }
    
    def _call_claude_with_tools(self, messages: List[Dict], system_prompt: str) -> Dict:
        """
        Call Claude API with tool/function calling capability
        """
        tools = self.get_available_tools()
        
        # Initial API call
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "system": system_prompt,
            "messages": messages,
            "tools": tools,
            "temperature": 0.7
        }
        
        print(f"🤖 Calling Claude with {len(tools)} tools available...")
        
        # Agentic loop: Claude can make multiple tool calls
        iteration = 0
        max_iterations = 3  # Reduced to prevent excessive API calls
        
        # Track tool calls to prevent duplicates
        called_tools = set()
        
        while iteration < max_iterations:
            iteration += 1
            print(f"\n🔄 Iteration {iteration}")
            
            # Add a small delay between iterations to prevent rate limiting
            if iteration > 1:
                import time
                time.sleep(2)  # Increased delay to 2 seconds between iterations
            
            try:
                response = self.bedrock_runtime.invoke_model(
                    modelId=self.model_id,
                    body=json.dumps(request_body)
                )
                
                response_body = json.loads(response['body'].read())
                print(f"📥 Claude response: {response_body.get('stop_reason')}")
                
                # Check stop reason
                stop_reason = response_body.get('stop_reason')
                
                if stop_reason == 'end_turn':
                    # Claude is done, extract final response
                    content = response_body.get('content', [])
                    text_response = ""
                    
                    for block in content:
                        if block.get('type') == 'text':
                            text_response += block.get('text', '')
                    
                    # Sanitize the response before returning
                    sanitized_response = self.sanitize_response(text_response)
                    
                    print(f"✅ Final response ready (sanitized)")
                    
                    return {
                        'status': 'success',
                        'message': sanitized_response,
                        'iterations': iteration
                    }
                
                elif stop_reason == 'tool_use':
                    # Claude wants to use tools
                    content = response_body.get('content', [])
                    
                    # Collect all tool calls first
                    tool_calls = []
                    for block in content:
                        if block.get('type') == 'tool_use':
                            tool_name = block.get('name')
                            tool_input = block.get('input', {})
                            
                            # Create a unique identifier for this tool call
                            tool_key = f"{tool_name}_{json.dumps(tool_input, sort_keys=True)}"
                            
                            # Skip if we've already called this exact tool with these parameters
                            if tool_key in called_tools:
                                print(f"⚠️ Skipping duplicate tool call: {tool_name}")
                                continue
                            
                            called_tools.add(tool_key)
                            tool_calls.append(block)
                    
                    # Execute tool calls and prepare results
                    tool_results = []
                    for tool_call in tool_calls:
                        tool_use_id = tool_call.get('id')
                        tool_name = tool_call.get('name')
                        tool_input = tool_call.get('input', {})
                        
                        print(f"🔧 Tool call: {tool_name}")
                        
                        # Execute the tool
                        tool_result = self.execute_tool(tool_name, tool_input)
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "content": json.dumps(tool_result)
                        })
                    
                    # Add assistant's tool use message
                    messages.append({
                        "role": "assistant",
                        "content": content  # This includes both text and tool_use blocks
                    })
                    
                    # Add tool results as user message
                    messages.append({
                        "role": "user", 
                        "content": tool_results
                    })
                    
                    # Update request body for next iteration
                    request_body["messages"] = messages
                    
                else:
                    # Unexpected stop reason
                    print(f"⚠️ Unexpected stop reason: {stop_reason}")
                    return {
                        'status': 'error',
                        'message': f'Unexpected response from AI: {stop_reason}',
                        'raw_response': response_body
                    }
                    
            except Exception as e:
                error_msg = str(e)
                if "ThrottlingException" in error_msg or "Too many requests" in error_msg:
                    print(f"⚠️ Rate limited by Bedrock API. Waiting before retry...")
                    import time
                    time.sleep(2)  # Wait 2 seconds before retry
                    
                    # If this is the last iteration, return an error
                    if iteration >= max_iterations - 1:
                        return {
                            'status': 'error',
                            'message': 'Rate limited by AI service. Please try again in a few moments.',
                            'error_type': 'rate_limit'
                        }
                    continue
                else:
                    # Other error, re-raise
                    raise e
        
        # Max iterations reached
        return {
            'status': 'error',
            'message': 'Maximum iterations reached. The query might be too complex.',
            'iterations': iteration
        }
