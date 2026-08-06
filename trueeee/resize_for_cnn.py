import os
import cv2
import numpy as np
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# === Input and Output Paths
input_dir = config.DETECTED_DIR / "result2" / "segments"
output_dir = config.DETECTED_DIR / "segments_padded2"
output_dir.mkdir(parents=True, exist_ok=True)

def pad_to_center(img, final_size=128, pad_value=255):
    h, w = img.shape[:2]

    # Create white background
    if len(img.shape) == 3:
        canvas = np.ones((final_size, final_size, 3), dtype=np.uint8) * pad_value
    else:
        canvas = np.ones((final_size, final_size), dtype=np.uint8) * pad_value

    # Center offsets
    x_offset = (final_size - w) // 2
    y_offset = (final_size - h) // 2

    # Paste the image
    canvas[y_offset:y_offset + h, x_offset:x_offset + w] = img
    return canvas

# === Process each image
for img_file in input_dir.glob("*.png"):
    img = cv2.imread(str(img_file), cv2.IMREAD_UNCHANGED)
    if img is None:
        print(f"⚠️ Could not read {img_file.name}")
        continue

    h, w = img.shape[:2]
    if h > 128 or w > 128:
        print(f"⛔ Skipped oversized image: {img_file.name} ({w}x{h})")
        continue

    padded = pad_to_center(img)
    save_path = output_dir / img_file.name
    cv2.imwrite(str(save_path), padded)
    print(f"✅ Saved padded image: {save_path}")
