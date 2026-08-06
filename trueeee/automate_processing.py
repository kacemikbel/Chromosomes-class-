from clean_chromosomes import process_all_chromosomes
from resize_cropped import process_images
import os
import cv2
from pathlib import Path

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def upscale_images(input_dir, scale_factor=1.37):
    """
    Upscale all images in input_dir by the given scale factor and overwrite them.
    """
    input_dir = Path(input_dir)
    print(f"🔼 Upscaling images in: {input_dir} by factor {scale_factor}")

    for img_path in input_dir.glob("*.png"):
        img = cv2.imread(str(img_path))
        if img is None:
            print(f"⚠️ Could not read {img_path}")
            continue

        h, w = img.shape[:2]
        new_size = (int(w * scale_factor), int(h * scale_factor))
        upscaled = cv2.resize(img, new_size, interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(str(img_path), upscaled)
        print(f"✅ Upscaled: {img_path.name}")

def process_single_image(_):
    """
    Process all segmented images through:
    1. Upscale by 1.37
    2. Cleaning
    3. Resizing
    """

    # 🔥 FIXED INPUT PATH
    item_dir = Path(r"C:\Users\safwe\Desktop\detected2\sam_segments")
    crops_dir = Path(r"C:\Users\safwe\Desktop\trueeee\detected\results\crops")
    clean_dir = crops_dir / "clean"
    resized_dir = crops_dir / "resized"

    os.makedirs(clean_dir, exist_ok=True)
    os.makedirs(resized_dir, exist_ok=True)

    # Step 1: Upscale all segment images
    upscale_images(item_dir, scale_factor=1.37)

    # Step 2: Clean
    print("Step 2: Cleaning chromosome images...")
    process_all_chromosomes(str(item_dir), str(clean_dir))

    # Step 3: Resize
    print("Step 3: Resizing chromosome images...")
    process_images(str(clean_dir), str(resized_dir))

    print(f"\n✅ Processing complete!")
    print(f"Results saved in:\n- Cleaned: {clean_dir}\n- Resized: {resized_dir}")

def main():
    process_single_image(None)

if __name__ == "__main__":
    main()
