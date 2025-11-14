#!/usr/bin/env python3
"""
Test script for the Background Replacer tool
"""

from Tools.background_replacer import BackgroundReplacer
import os

def test_background_replacement():
    """Test the background replacer functionality"""

    # Initialize the tool
    replacer = BackgroundReplacer()

    # Test paths
    subject_image = "output_images/test.jpg"
    background_image = "output_images/background.jpg"
    output_image = "output_images/test_output.jpg"

    print("🧪 Testing Background Replacer Tool")
    print("=" * 50)

    # Check if input files exist
    if not os.path.exists(subject_image):
        print(f"❌ Subject image not found: {subject_image}")
        return

    if not os.path.exists(background_image):
        print(f"❌ Background image not found: {background_image}")
        return

    print(f"📸 Subject image: {subject_image}")
    print(f"🎨 Background image: {background_image}")
    print(f"💾 Output will be saved as: {output_image}")
    print()

    # Test background replacement
    print("🔄 Replacing background...")
    result = replacer.replace_background(
        subject_path=subject_image,
        background_path=background_image,
        output_path=output_image
    )

    print(f"📊 Result: {result['status']}")
    if result['status'] == 'success':
        print(f"✅ Success! Output saved as: {result['output_image_path']}")
        print(f"📏 Subject size: {result['subject_size']}")
        print(f"📏 Background size: {result['background_size']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")

    print()
    print("🔄 Testing background removal only...")
    transparent_result = replacer.remove_background(subject_image)

    print(f"📊 Transparent result: {transparent_result['status']}")
    if transparent_result['status'] == 'success':
        print(f"✅ Transparent image saved as: {transparent_result['transparent_image_path']}")
    else:
        print(f"❌ Error: {transparent_result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    test_background_replacement()
