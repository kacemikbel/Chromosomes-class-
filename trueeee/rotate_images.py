import os
import cv2
import numpy as np
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from tqdm import tqdm

def rotate_image_full_canvas(image, angle):
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)

    # Rotation matrix
    M = cv2.getRotationMatrix2D(center, angle, 1.0)

    # Compute new bounding dimensions
    cos = np.abs(M[0, 0])
    sin = np.abs(M[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))

    # Adjust the rotation matrix to take into account translation
    M[0, 2] += (new_w / 2) - center[0]
    M[1, 2] += (new_h / 2) - center[1]

    # Perform the rotation
    return cv2.warpAffine(image, M, (new_w, new_h), borderValue=(255, 255, 255))

def rotate_and_save_images(input_dir, output_dir, angle_step=20):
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
                image = cv2.imread(str(image_path))
                if image is None:
                    continue

                # Skip already rotated images
                if '_rot' in image_path.stem:
                    continue

                # Get base name (without _mirrored if present)
                base_name = image_path.stem.replace('_mirrored', '')
                is_mirrored = '_mirrored' in image_path.stem

                for angle in range(0, 360, angle_step):
                    rotated_image = rotate_image_full_canvas(image, angle)
                    # Add _mirrored back to the filename if it was mirrored
                    mirror_suffix = '_mirrored' if is_mirrored else ''
                    output_filename = f"{base_name}{mirror_suffix}_rot{angle}{image_path.suffix}"
                    cv2.imwrite(str(subdir_output / output_filename), rotated_image)

    print("✅ Rotation with full canvas adjustment completed.")

if __name__ == "__main__":
    # Base directory
    base_dir = str(config.TRUEEEE_DIR)
    
    # Input and output directories
    input_dir = os.path.join(base_dir, "enhanced", "labeled_crops")
    output_dir = os.path.join(base_dir, "enhanced", "labeled_rotated_crops")
    
    # Run the rotation
    rotate_and_save_images(
        input_dir=input_dir,
        output_dir=output_dir,
        angle_step=20
    ) 