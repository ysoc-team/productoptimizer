"""
Quick Test Script for Image Enhancement
This script tests the image transformer directly
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from main import image_transformer

def test_image_enhancement():
    """Test image enhancement with a sample image"""
    
    print("=" * 80)
    print("🧪 TESTING IMAGE ENHANCEMENT")
    print("=" * 80)
    
    # Test image URL
    test_url = "https://m.media-amazon.com/images/I/61RKX+f9lqL._AC_SL1500_.jpg"
    
    print(f"\n📸 Testing with image: {test_url}")
    print(f"🔧 Using: Google Vision AI + PIL Enhancement")
    print(f"\n⏳ Processing... (this may take 5-10 seconds)\n")
    
    # Call the image transformer
    result = image_transformer(test_url)
    
    print("\n" + "=" * 80)
    print("📊 RESULTS")
    print("=" * 80)
    
    if result.get('status') == 'success':
        print("✅ SUCCESS!")
        print(f"\n📁 Saved to: {result.get('transformed_image_path')}")
        print(f"🤖 Model: {result.get('model_used')}")
        
        # Show analysis
        analysis = result.get('analysis', {})
        if analysis:
            print(f"\n🔍 AI ANALYSIS:")
            print(f"   Labels detected: {', '.join(analysis.get('detected_labels', [])[:5])}")
            
            objects = analysis.get('detected_objects', [])
            if objects:
                print(f"   Objects found: {len(objects)}")
                for obj in objects[:3]:
                    print(f"      - {obj['name']}: {obj['confidence']}% confidence")
            
            colors = analysis.get('dominant_colors', [])
            if colors:
                print(f"   Dominant colors: {len(colors)}")
                for color in colors[:2]:
                    print(f"      - {color['color']}: {color['score']}% score")
        
        # Show enhancements
        enhancements = result.get('enhancements_applied', [])
        if enhancements:
            print(f"\n✨ ENHANCEMENTS APPLIED:")
            for enhancement in enhancements:
                print(f"   • {enhancement}")
        
        print(f"\n🎉 Image enhancement completed successfully!")
        print(f"💡 You can view the enhanced image at: {result.get('transformed_image_path')}")
        
    else:
        print("❌ FAILED!")
        print(f"Error: {result.get('message')}")
        print(f"Error type: {result.get('error_type')}")
    
    print("\n" + "=" * 80)
    return result

if __name__ == "__main__":
    try:
        result = test_image_enhancement()
        
        # Exit with appropriate code
        if result.get('status') == 'success':
            print("\n✅ All tests passed!")
            sys.exit(0)
        else:
            print("\n❌ Test failed!")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ EXCEPTION: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
