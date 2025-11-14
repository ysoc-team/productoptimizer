from strands import Agent, tool
from strands_tools import file_write, journal, bright_data
import requests
from serpapi import GoogleSearch
import boto3
import json
import base64
import uuid
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# -------------------------
# CONFIGURATION
# -------------------------
# Load configuration from environment variables
AWS_PROFILE = os.getenv("AWS_PROFILE", "clarivate-lscs-scratch")
BEDROCK_IMAGE_REGION = os.getenv("BEDROCK_IMAGE_REGION", "us-west-2")
BEDROCK_VIDEO_REGION = os.getenv("BEDROCK_VIDEO_REGION", "us-east-1")

# Set AWS profile for Strands Agent LLM operations
os.environ["AWS_PROFILE"] = AWS_PROFILE

# -------------------------
# TOOLS
# -------------------------
# @tool
# def fetch_product_metadata(url: str) -> dict:
#     """Fetch product metadata from an Amazon URL. """
#     #search_term = url.split("/dp/")[1].split("/")[0]
#     # Use bright_data tool to scrape the Amazon page
#     scraped_content = bright_data(action="scrape_as_markdown", url=url)
#     return {
#         "Product Details": scraped_content
#     }

@tool
def competitor_analysis(query: str) -> str:
    """Find competitor products and return their metadata/keywords.
    Extract titles, prices, and review counts from Amazon search results using SerpApi
    
    Args:
        api_key (str): Your SerpApi API key
        search_term (str): The search term for Amazon products
    
    Returns:
        list: List of dictionaries containing product information
    """
    
    # Set up search parameters
    api_key = os.getenv("SERPAPI_KEY", "8c0b0ebf2e04cbd45fae13e38ac778e6234d3c1f84169b95d769e0ebf018ad16")
    search_term = query
    print(f"Searching for ASIN: {search_term}")
    params = {
        "api_key": api_key,
        "engine": "amazon",
        "k": search_term
    }
    
    # Perform the search
    search = GoogleSearch(params)
    results = search.get_dict()
    
    # Extract product data
    products = []
    
    # Check if organic results exist
    if "organic_results" in results:
        for item in results["organic_results"]:
            product_data = {}
            
            # Extract title
            if "title" in item:
                product_data["title"] = item["title"]
            
            # Extract product link/URL
            if "link" in item:
                product_data["url"] = item["link"]
            
            # Extract ASIN
            if "asin" in item:
                product_data["asin"] = item["asin"]
            
            # Extract price
            if "price" in item:
                product_data["price"] = item["price"]
            elif "price_raw" in item:
                product_data["price"] = item["price_raw"]
            
            # Extract review count
            if "reviews" in item:
                product_data["review_count"] = item["reviews"]
            elif "rating" in item and isinstance(item["rating"], dict) and "reviews" in item["rating"]:
                product_data["review_count"] = item["rating"]["reviews"]
            
            # Only add products that have at least a title
            if "title" in product_data:
                products.append(product_data)
    return products

# @tool
# def seo_text_generator(product_info: dict) -> dict:
#     """Generate SEO-friendly title, bullets, and description using Bedrock LLM."""
#     # TODO: Call Bedrock Titan/Claude via AgentCore
#     return {
#         "title": f"SEO Optimized: {product_info.get('title')}",
#         "bullets": ["High Quality", "Affordable", "Best Seller"],
#         "description": "This is an SEO-optimized description for higher visibility."
#     }

@tool
def image_transformer(image_url: str, style: str = "professional product photoshoot") -> dict:
    """
    Transform product images into professional photoshoot-quality images using AWS Bedrock Titan.
    
    Uses Amazon Bedrock's Titan Image Generator v2 to create professional variations of product images.
    Supports both HTTP URLs and data URLs (base64 encoded).
    
    Args:
        image_url: URL of the product image to transform (HTTP URL or data:image URL)
        style: Description of desired transformation (default: "professional product photoshoot")
    
    Returns:
        dict: Contains status, transformed image data, and metadata
    """
    try:
        # Handle both HTTP URLs and data URLs
        if image_url.startswith('data:'):
            # Extract base64 data from data URL
            print(f"📸 Processing data URL (base64 encoded image)...")
            if 'base64,' in image_url:
                input_image_base64 = image_url.split('base64,')[1]
            else:
                return {
                    "status": "error",
                    "message": "Invalid data URL format. Expected 'data:image/...;base64,...'",
                    "original_url": image_url[:50] + "..."
                }
            print(f"✅ Extracted base64 data ({len(input_image_base64)} chars)")
        else:
            # Download from HTTP URL
            print(f"📸 Downloading image from: {image_url}")
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            # Get image bytes and encode to base64
            image_bytes = response.content
            input_image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            print(f"✅ Downloaded and encoded ({len(image_bytes)} bytes)")
        
        # Initialize Bedrock client
        print(f"🤖 Initializing AWS Bedrock Titan Image Generator...")
        bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name=BEDROCK_IMAGE_REGION
        )
        
        # Prepare the request body for Titan Image Generator
        # Using IMAGE_VARIATION task to transform the product image
        request_body = {
            "taskType": "IMAGE_VARIATION",
            "imageVariationParams": {
                "text": f"{style}. Maintain all original product details and appearance exactly as shown.",
                "images": [input_image_base64],
                "similarityStrength": 0.8  # Higher similarity to preserve product details
            },
            "imageGenerationConfig": {
                "numberOfImages": 1,
                "quality": "premium",
                "height": 1024,
                "width": 1024,
                "cfgScale": 8.0,
                "seed": 0
            }
        }
        
        print(f"🎨 Transforming image with Titan Image Generator...")
        print(f"   Style: {style}")
        print(f"   Region: {BEDROCK_IMAGE_REGION}")
        
        # Call Bedrock Titan Image Generator
        model_id = "amazon.titan-image-generator-v2:0"
        response = bedrock.invoke_model(
            modelId=model_id,
            contentType="application/json",
            accept="application/json",
            body=json.dumps(request_body)
        )
        
        # Parse the response
        response_body = json.loads(response['body'].read())
        
        # Extract the generated image
        if 'images' in response_body and len(response_body['images']) > 0:
            generated_image_base64 = response_body['images'][0]
            
            # Save the transformed image
            output_dir = "output_images"
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate unique filename
            image_id = str(uuid.uuid4())[:8]
            output_filename = f"titan_transformed_{image_id}.png"
            output_path = os.path.join(output_dir, output_filename)
            
            # Decode and save the image
            image_data = base64.b64decode(generated_image_base64)
            with open(output_path, 'wb') as f:
                f.write(image_data)
            
            print(f"✅ Image transformed successfully! Saved to: {output_path}")
            
            return {
                "status": "success",
                "original_url": image_url,
                "transformed_image_path": output_path,
                "transformed_image_base64": generated_image_base64,
                "style": style,
                "model_used": "Amazon Bedrock Titan Image Generator v2",
                "model_id": model_id,
                "region": BEDROCK_IMAGE_REGION,
                "configuration": {
                    "quality": "premium",
                    "dimensions": "1024x1024",
                    "similarity_strength": 0.7
                },
                "message": f"Product image transformed using AWS Bedrock Titan. Saved to {output_path}"
            }
        else:
            return {
                "status": "error",
                "message": "No image generated by Titan model",
                "original_url": image_url
            }
            
    except boto3.exceptions.Boto3Error as e:
        return {
            "status": "error",
            "message": f"AWS Bedrock error: {str(e)}",
            "original_url": image_url,
            "error_type": "Boto3Error"
        }
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": f"Failed to download image: {str(e)}",
            "original_url": image_url,
            "error_type": "RequestException"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Image transformation failed: {str(e)}",
            "original_url": image_url,
            "error_type": type(e).__name__
        }

@tool
def image_to_video(image_path: str, prompt: str = "Showcase this product with smooth camera movement", duration: int = 6) -> dict:
    """
    Convert product image into a professional product video using AWS Bedrock Nova Reel.
    
    Uses Amazon Bedrock's Nova Reel model to generate videos from product images.
    Creates engaging product showcase videos with camera movements and effects.
    
    Args:
        image_path: Path to the product image file (local path or base64 string)
        prompt: Text description for video generation (e.g., "360-degree product showcase")
        duration: Video duration in seconds (6 is optimal for product videos)
    
    Returns:
        dict: Contains status, video data in base64, and metadata
    """
    try:
        print(f"🎬 Starting video generation with Nova Reel...")
        
        # Read the image file and convert to base64
        if os.path.exists(image_path):
            print(f"📸 Reading image from: {image_path}")
            with open(image_path, 'rb') as f:
                image_bytes = f.read()
            input_image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        else:
            # Assume it's already base64 encoded
            input_image_base64 = image_path
            print(f"📸 Using provided base64 image data")
        
        # Initialize Bedrock client
        print(f"🤖 Initializing AWS Bedrock Nova Reel...")
        bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name=BEDROCK_VIDEO_REGION
        )
        
        # Prepare the request body for Nova Reel
        # Nova Reel requires a specific structure for the converse API
        request_body = {
            "schemaVersion": "video-1.0",
            "taskType": "TEXT_VIDEO",
            "textToVideoParams": {
                "text": prompt
            },
            "videoGenerationConfig": {
                "durationSeconds": duration,
                "fps": 24,
                "dimension": "1280x720",
                "seed": 0
            }
        }
        
        # Add image conditioning if provided
        if input_image_base64:
            request_body["textToVideoParams"]["images"] = [
                {
                    "format": "png",
                    "source": {
                        "bytes": input_image_base64
                    }
                }
            ]
        
        print(f"🎥 Generating video...")
        print(f"   Prompt: {prompt}")
        print(f"   Duration: {duration} seconds")
        print(f"   Region: {BEDROCK_VIDEO_REGION}")
        
        # Call Bedrock Nova Reel
        # Note: Nova Reel uses the Converse API, not InvokeModel
        model_id = "amazon.nova-reel-v1:0"
        
        # Try using Converse API instead of InvokeModel
        try:
            # Build the message content
            message_content = [
                {
                    "text": prompt
                }
            ]
            
            # Add image if provided
            if input_image_base64:
                message_content.insert(0, {
                    "image": {
                        "format": "png",
                        "source": {
                            "bytes": base64.b64decode(input_image_base64)
                        }
                    }
                })
            
            response = bedrock.converse(
                modelId=model_id,
                messages=[
                    {
                        "role": "user",
                        "content": message_content
                    }
                ],
                inferenceConfig={
                    "maxTokens": 512,
                    "temperature": 0.7
                }
            )
            
            print(f"✅ Converse API response received")
            
            # Extract video from response
            # Nova Reel returns video in the output content
            output = response.get('output', {})
            message = output.get('message', {})
            content = message.get('content', [])
            
            for item in content:
                if 'video' in item:
                    video_data = item['video']
                    generated_video_base64 = base64.b64encode(video_data).decode('utf-8')
                    
                    # Save the video
                    output_dir = "output_videos"
                    os.makedirs(output_dir, exist_ok=True)
                    
                    # Generate unique filename
                    video_id = str(uuid.uuid4())[:8]
                    output_filename = f"nova_reel_{video_id}.mp4"
                    output_path = os.path.join(output_dir, output_filename)
                    
                    # Save the video
                    with open(output_path, 'wb') as f:
                        f.write(video_data)
                    
                    print(f"✅ Video generated successfully! Saved to: {output_path}")
                    
                    return {
                        "status": "success",
                        "video_path": output_path,
                        "video_base64": generated_video_base64,
                        "prompt": prompt,
                        "duration_seconds": duration,
                        "model_used": "Amazon Bedrock Nova Reel (Converse API)",
                        "model_id": model_id,
                        "region": BEDROCK_VIDEO_REGION,
                        "configuration": {
                            "fps": 24,
                            "dimension": "1280x720",
                            "format": "mp4"
                        },
                        "message": f"Product video generated using AWS Bedrock Nova Reel. Saved to {output_path}"
                    }
            
            return {
                "status": "error",
                "message": "No video found in Converse API response",
                "response": str(response)
            }
            
        except Exception as converse_error:
            print(f"⚠️  Converse API failed: {converse_error}")
            print(f"🔄 Trying InvokeModel API...")
            
            # Fallback to InvokeModel with correct format
            response = bedrock.invoke_model(
                modelId=model_id,
                body=json.dumps(request_body)
            )
            
            # Parse the response
            response_body = json.loads(response['body'].read())
        
        # Extract the generated video
        if 'video' in response_body:
            generated_video_base64 = response_body['video']
            
            # Save the video
            output_dir = "output_videos"
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate unique filename
            video_id = str(uuid.uuid4())[:8]
            output_filename = f"nova_reel_{video_id}.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            # Decode and save the video
            video_data = base64.b64decode(generated_video_base64)
            with open(output_path, 'wb') as f:
                f.write(video_data)
            
            print(f"✅ Video generated successfully! Saved to: {output_path}")
            
            return {
                "status": "success",
                "video_path": output_path,
                "video_base64": generated_video_base64,
                "prompt": prompt,
                "duration_seconds": duration,
                "model_used": "Amazon Bedrock Nova Reel",
                "model_id": model_id,
                "region": BEDROCK_VIDEO_REGION,
                "configuration": {
                    "fps": 24,
                    "dimension": "1280x720",
                    "format": "mp4"
                },
                "message": f"Product video generated using AWS Bedrock Nova Reel. Saved to {output_path}"
            }
        else:
            return {
                "status": "error",
                "message": "No video generated by Nova Reel model",
                "response": response_body
            }
            
    except boto3.exceptions.Boto3Error as e:
        return {
            "status": "error",
            "message": f"AWS Bedrock error: {str(e)}",
            "error_type": "Boto3Error"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Video generation failed: {str(e)}",
            "error_type": type(e).__name__,
            "traceback": str(e)
        }


# -------------------------
# SPECIALIZED AGENTS
# -------------------------

product_research_agent = Agent(
    system_prompt="You are a product research specialist who compares Amazon product metadata",
    tools=[competitor_analysis, bright_data]  # Added bright_data tool
)

# seo_content_agent = Agent(
#     system_prompt="You are an SEO copywriter that generates Amazon-friendly titles, descriptions, and bullet points",
#     tools=[seo_text_generator]
# )

media_agent = Agent(
    system_prompt="You are a creative media expert who enhances product images and creates product videos",
    tools=[image_transformer, image_to_video]
)

# -------------------------
# WRAP SPECIALISTS AS TOOLS
# -------------------------

@tool
def product_research(name: str) -> str:
    response = product_research_agent(name)
    return str(response)

# @tool
# def seo_content(product_info: dict) -> str:
#     response = seo_content_agent(product_info)
#     return str(response)

@tool
def media_enhancer(image_url: str) -> str:
    response = media_agent(image_url)
    return str(response)

# -------------------------
# ORCHESTRATOR AGENT
# -------------------------

amz_optimizer = Agent(
    system_prompt="""You are an executive Amazon SEO assistant. You coordinate research, content, and media agents to optimize a seller's product listing.

CRITICAL OUTPUT RULES:
1. You MUST respond with valid JSON ONLY
2. Never include explanatory text before or after the JSON
3. Never use markdown tables or comparison matrices
4. Never use checkmarks (✓, ✅, ❌) or decorative symbols
5. Never use pipe characters (|) for tables
6. All content must be plain text strings or arrays
7. Follow the exact JSON structure provided in the user prompt

Your responses will be parsed as JSON, so any non-JSON content will cause errors.""",
    tools=[product_research, image_transformer, image_to_video]
)

# -------------------------
# TEST CODE (commented out - uncomment to test)
# -------------------------
# product = "https://www.amazon.com/dp/B0D5CLSMFB?th=1"
# result = amz_optimizer(f"Optimize this product: Boat boombox 110. 1. Find the competators for the products and check the SEO keywords used in the same. 2. Based on the findings, generate Very SEO Friendly title, description, metadata and other relevant data for the product. 3. Enhance its first image.")
# result = amz_optimizer(f"Optimize this product: {product}. 1. Find the details of the product from the url. 2. Find the competators for the products and check the SEO keywords used in the same. 3. Based on the findings, generate Very SEO Friendly title, description, metadata and other relevant data for the product.")
# result = amz_optimizer(f"transform this product image into a professional image : https://starryeyes.media/wp-content/uploads/2022/01/Screen-Shot-2022-01-19-at-10.14.20-AM.png")
# print(result)

# To test, run: python main.py
if __name__ == "__main__":
    # Test image transformation
    test_url = "https://starryeyes.media/wp-content/uploads/2022/01/Screen-Shot-2022-01-19-at-10.14.20-AM.png"
    # print(f"Testing image transformer with: {test_url}")
    # result = image_transformer(test_url)
    result = image_to_video(test_url)
    print(f"\nResult: {result}")

