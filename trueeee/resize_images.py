import os
import cv2
import numpy as np
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from tqdm import tqdm

def pad_to_square_and_resize(img, final_size=128, color=(255, 255, 255)):
    h, w = img.shape[:2]
    size = max(h, w)
    top = (size - h) // 2
    bottom = size - h - top
    left = (size - w) // 2
    right = size - w - left
    padded_img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    resized_img = cv2.resize(padded_img, (final_size, final_size), interpolation=cv2.INTER_AREA)
    return resized_img

def process_directory(input_dir, output_dir, final_size=128):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Get all subdirectories
    subdirs = [d for d in input_dir.iterdir() if d.is_dir()]
    
    for subdir in tqdm(subdirs, desc="Processing subdirectories"):
        subdir_name = subdir.name
        subdir_output = output_dir / subdir_name
        subdir_output.mkdir(parents=True, exist_ok=True)

        # Process all images in the subdirectory
        for image_path in subdir.glob("*.*"):
            if image_path.suffix.lower() in {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}:
                img = cv2.imread(str(image_path))
                if img is None:
                    print(f"Could not read: {image_path}")
                    continue
                
                # Process the image
                final_img = pad_to_square_and_resize(img, final_size=final_size)
                
                # Save in the output directory
                output_path = subdir_output / image_path.name
                cv2.imwrite(str(output_path), final_img)
                print(f"Processed: {image_path} -> {output_path}")

if __name__ == "__main__":
    # Base directory
    base_dir = str(config.TRUEEEE_DIR)
    
    # Input and output directories
    input_dir = os.path.join(base_dir, "enhanced", "labeled_rotated_crops")
    output_dir = os.path.join(base_dir, "enhanced", "labeled_resized_crops")
    
    # Process the directory
    process_directory(input_dir, output_dir, final_size=128)
    
    print("✅ Image resizing completed!") 