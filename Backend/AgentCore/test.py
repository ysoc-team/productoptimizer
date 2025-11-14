# file: change_background_ai.py

from PIL import Image
from rembg import remove
import os

# -------------------------------
# CONFIGURATION
# -------------------------------
INPUT_IMAGE_PATH = "output_images/test.jpg"
NEW_BG_PATH = "output_images/background.jpg"
OUTPUT_IMAGE_PATH = "output_images/output_image.jpg"

# Ensure output directory exists
os.makedirs(os.path.dirname(OUTPUT_IMAGE_PATH), exist_ok=True)

# -------------------------------
# REMOVE BACKGROUND USING AI
# -------------------------------
with open(INPUT_IMAGE_PATH, "rb") as f:
    input_image_data = f.read()

# rembg returns PNG bytes with transparent background
output_data = remove(input_image_data)

with open("temp_transparent.png", "wb") as f:
    f.write(output_data)

# Load transparent subject and new background
subject = Image.open("temp_transparent.png").convert("RGBA")
background = Image.open(NEW_BG_PATH).convert("RGBA")
background = background.resize(subject.size)

# Composite subject onto new background
final_image = Image.alpha_composite(background, subject).convert("RGB")

# Save result
final_image.save(OUTPUT_IMAGE_PATH)
print(f"Output image saved as {OUTPUT_IMAGE_PATH}")
