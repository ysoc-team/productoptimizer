"""
AI-Powered Background Replacer Tool

Uses AI to automatically remove backgrounds from product images and composite them
onto new backgrounds. Perfect for creating professional product photos for e-commerce.
"""

from PIL import Image
from rembg import remove
import os
from typing import Dict, Optional
import io


class BackgroundReplacer:
    """
    AI-powered tool for removing image backgrounds and replacing them with new ones.
    Uses the rembg library for background removal and PIL for image compositing.
    """

    def __init__(self):
        """
        Initialize the Background Replacer tool
        """
        pass

    def remove_background(self, image_path: str, output_path: Optional[str] = None) -> Dict:
        """
        Remove background from an image using AI

        Args:
            image_path: Path to the input image
            output_path: Optional path to save the transparent image (PNG format)

        Returns:
            dict: Status and path to the transparent image
        """
        try:
            if not os.path.exists(image_path):
                return {
                    'status': 'error',
                    'error': f'Input image not found: {image_path}'
                }

            # Read input image
            with open(image_path, "rb") as f:
                input_image_data = f.read()

            # Remove background using AI
            output_data = remove(input_image_data)

            # Generate output path if not provided
            if output_path is None:
                base_name = os.path.splitext(os.path.basename(image_path))[0]
                output_path = f"output_images/{base_name}_transparent.png"

            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # Save transparent image
            with open(output_path, "wb") as f:
                f.write(output_data)

            return {
                'status': 'success',
                'transparent_image_path': output_path,
                'message': f'Background removed successfully. Transparent image saved as {output_path}'
            }

        except Exception as e:
            return {
                'status': 'error',
                'error': f'Error removing background: {str(e)}'
            }

    def replace_background(self, subject_path: str, background_path: str,
                          output_path: Optional[str] = None,
                          resize_background: bool = True) -> Dict:
        """
        Replace the background of an image with a new one

        Args:
            subject_path: Path to the subject image (will have background removed if needed)
            background_path: Path to the new background image
            output_path: Optional path to save the final image
            resize_background: Whether to resize background to match subject dimensions

        Returns:
            dict: Status and path to the final image
        """
        try:
            if not os.path.exists(subject_path):
                return {
                    'status': 'error',
                    'error': f'Subject image not found: {subject_path}'
                }

            if not os.path.exists(background_path):
                return {
                    'status': 'error',
                    'error': f'Background image not found: {background_path}'
                }

            # Step 1: Remove background from subject (always do this for consistency)
            print(f"🔄 Removing background from {subject_path}")
            with open(subject_path, "rb") as f:
                subject_data = f.read()
            transparent_data = remove(subject_data)

            # Save temporary transparent image (like original test.py)
            temp_transparent_path = "temp_transparent.png"
            with open(temp_transparent_path, "wb") as f:
                f.write(transparent_data)

            # Load transparent subject
            subject = Image.open(temp_transparent_path).convert("RGBA")
            print(f"📏 Subject loaded: {subject.size}, mode: {subject.mode}")

            # Step 2: Load and prepare background
            background = Image.open(background_path).convert("RGBA")
            print(f"📏 Background loaded: {background.size}, mode: {background.mode}")

            if resize_background:
                background = background.resize(subject.size)
                print(f"📏 Background resized to: {background.size}")

            # Step 3: Composite subject onto background (background first, then subject)
            print("🎨 Compositing images...")
            final_image = Image.alpha_composite(background, subject).convert("RGB")
            print(f"📏 Final image: {final_image.size}, mode: {final_image.mode}")

            # Step 4: Generate output path if not provided
            if output_path is None:
                subject_name = os.path.splitext(os.path.basename(subject_path))[0]
                background_name = os.path.splitext(os.path.basename(background_path))[0]
                output_path = f"output_images/{subject_name}_on_{background_name}.jpg"

            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # Step 5: Save final image
            final_image.save(output_path, quality=95)
            print(f"💾 Saved to: {output_path}")

            # Clean up temp file
            if os.path.exists(temp_transparent_path):
                os.remove(temp_transparent_path)

            return {
                'status': 'success',
                'output_image_path': output_path,
                'message': f'Background replaced successfully. Final image saved as {output_path}',
                'subject_size': subject.size,
                'background_size': background.size
            }

        except Exception as e:
            return {
                'status': 'error',
                'error': f'Error replacing background: {str(e)}'
            }

    def process_product_image(self, product_image_path: str,
                            background_options: list = None,
                            output_dir: str = "output_images") -> Dict:
        """
        Process a product image with multiple background options

        Args:
            product_image_path: Path to the product image
            background_options: List of background image paths to try
            output_dir: Directory to save processed images

        Returns:
            dict: Status and list of processed images
        """
        try:
            if not os.path.exists(product_image_path):
                return {
                    'status': 'error',
                    'error': f'Product image not found: {product_image_path}'
                }

            # Default background options if none provided
            if background_options is None:
                background_options = [
                    "output_images/background.jpg",  # Try default background
                ]

            results = []
            successful_processes = 0

            # First, create transparent version
            transparent_result = self.remove_background(product_image_path)
            if transparent_result['status'] == 'success':
                results.append({
                    'type': 'transparent',
                    'path': transparent_result['transparent_image_path'],
                    'status': 'success'
                })

                # Then try each background
                for bg_path in background_options:
                    if os.path.exists(bg_path):
                        product_name = os.path.splitext(os.path.basename(product_image_path))[0]
                        bg_name = os.path.splitext(os.path.basename(bg_path))[0]
                        output_path = f"{output_dir}/{product_name}_on_{bg_name}.jpg"

                        bg_result = self.replace_background(
                            transparent_result['transparent_image_path'],
                            bg_path,
                            output_path
                        )

                        if bg_result['status'] == 'success':
                            successful_processes += 1

                        results.append({
                            'type': 'background_replacement',
                            'background': bg_path,
                            'output_path': output_path,
                            'status': bg_result['status'],
                            'error': bg_result.get('error', '')
                        })
                    else:
                        results.append({
                            'type': 'background_replacement',
                            'background': bg_path,
                            'status': 'error',
                            'error': 'Background image not found'
                        })

            return {
                'status': 'success',
                'product_image': product_image_path,
                'results': results,
                'successful_processes': successful_processes,
                'message': f'Processed product image with {successful_processes} background options'
            }

        except Exception as e:
            return {
                'status': 'error',
                'error': f'Error processing product image: {str(e)}'
            }


# Example usage
if __name__ == "__main__":
    # Initialize the tool
    replacer = BackgroundReplacer()

    # Example: Replace background of a product image
    result = replacer.replace_background(
        subject_path="output_images/test.jpg",
        background_path="output_images/background.jpg",
        output_path="output_images/final_product.jpg"
    )

    print("Background replacement result:")
    print(result)
