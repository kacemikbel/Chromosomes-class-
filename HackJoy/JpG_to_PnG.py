import os
from PIL import Image

# === Set the folder containing your .jpg images
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

input_folder = str(config.HACKJOY_DIR)

# === Loop through all files in the folder
for filename in os.listdir(input_folder):
    if filename.lower().endswith((".jpg", ".jpeg")):
        jpg_path = os.path.join(input_folder, filename)
        png_name = os.path.splitext(filename)[0] + ".png"
        png_path = os.path.join(input_folder, png_name)

        # Convert and save as PNG
        img = Image.open(jpg_path).convert("RGB")  # force RGB just in case
        img.save(png_path, "PNG")

        print(f"✅ Converted: {filename} → {png_name}")
