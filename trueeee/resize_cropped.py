import os
import cv2
import numpy as np
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from tqdm import tqdm

def upscale_and_pad(img, upscale_factor=1.37, final_size=128, bg_color=255):
    """
    Upscale image, preserve aspect ratio, and center it on a 128x128 white canvas.
    """
    h, w = img.shape[:2]

    # Step 1: Upscale
    new_w = int(w * upscale_factor)
    new_h = int(h * upscale_factor)
    upscaled = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

    # Step 2: Preserve aspect ratio, pad to 128x128
    result = np.full((final_size, final_size), bg_color, dtype=np.uint8)
    
    # Fit into 128x128 keeping aspect ratio
    scale = min(final_size / new_w, final_size / new_h)
    target_w = int(new_w * scale)
    target_h = int(new_h * scale)
    resized = cv2.resize(upscaled, (target_w, target_h), interpolation=cv2.INTER_AREA)

    pad_w = (final_size - target_w) // 2
    pad_h = (final_size - target_h) // 2
    result[pad_h:pad_h+target_h, pad_w:pad_w+target_w] = resized

    return result

def process_images(input_dir, output_dir, upscale_factor=1.37, final_size=128):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    image_files = list(input_dir.glob("*.png"))

    if not image_files:
        print(f"No PNG files found in {input_dir}")
        return

    print(f"\n🔁 Processing {len(image_files)} images (upscale + aspect-fit + pad)...")

    for img_path in tqdm(image_files, desc="Processing"):
        try:
            img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
            if img is None:
                print(f"⚠️ Could not read: {img_path}")
                continue

            final_img = upscale_and_pad(img, upscale_factor=upscale_factor, final_size=final_size)
            output_path = output_dir / f"{img_path.stem}_128x128.png"
            cv2.imwrite(str(output_path), final_img)

        except Exception as e:
            print(f"❌ Error processing {img_path.name}: {str(e)}")

    print(f"\n✅ All images saved to: {output_dir}")

if __name__ == "__main__":
    input_dir = str(config.CLEAN_DIR)
    output_dir = str(config.RESIZED_DIR)
    process_images(input_dir, output_dir, upscale_factor=1.37, final_size=128)
