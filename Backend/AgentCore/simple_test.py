#!/usr/bin/env python3
"""
Simple test for background replacement functionality
"""

from Tools.background_replacer import BackgroundReplacer
import os

def simple_background_test():
    """Simple test of background replacement"""

    # Initialize the tool
    replacer = BackgroundReplacer()

    # Test files
    subject = "output_images/test.jpg"
    background = "output_images/background.jpg"
    output = "output_images/simple_test_output.jpg"

    print("🧪 Simple Background Replacement Test")
    print("=" * 40)

    # Check files exist
    if not os.path.exists(subject):
        print(f"❌ Subject not found: {subject}")
        return
    if not os.path.exists(background):
        print(f"❌ Background not found: {background}")
        return

    print(f"📸 Subject: {subject}")
    print(f"🎨 Background: {background}")
    print(f"💾 Output: {output}")
    print()

    # Test replacement
    print("🔄 Replacing background...")
    result = replacer.replace_background(
        subject_path=subject,
        background_path=background,
        output_path=output
    )

    print(f"📊 Status: {result['status']}")
    if result['status'] == 'success':
        print(f"✅ Success! Saved to: {result['output_image_path']}")
        print(f"📏 Subject size: {result['subject_size']}")
        print(f"📏 Background size: {result['background_size']}")
    else:
        print(f"❌ Error: {result['error']}")

if __name__ == "__main__":
    simple_background_test()
