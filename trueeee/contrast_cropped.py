import os
import cv2
import numpy as np
from pathlib import Path
from tqdm import tqdm

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def enhance_contrast(img, contrast_factor=1.5):
    """
    Enhance the contrast of the image while preserving the white background
    """
    # Convert to float32 for calculations
    img_float = img.astype(np.float32) / 255.0
    
    # Create a mask for non-white pixels (assuming white is 255 in all channels)
    non_white_mask = np.any(img_float < 0.99, axis=2) if len(img.shape) == 3 else img_float < 0.99
    
    # Apply contrast enhancement only to non-white pixels
    if len(img.shape) == 3:  # Color image
        for c in range(3):
            channel = img_float[:,:,c]
            channel[non_white_mask] = np.clip((channel[non_white_mask] - 0.5) * contrast_factor + 0.5, 0, 1)
    else:  # Grayscale image
        img_float[non_white_mask] = np.clip((img_float[non_white_mask] - 0.5) * contrast_factor + 0.5, 0, 1)
    
    # Convert back to uint8
    enhanced = (img_float * 255).astype(np.uint8)
    return enhanced

def process_images(input_dir, output_dir, contrast_factor=1.5):
    """
    Process all images in the input directory
    """
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Get all image files
    image_files = list(input_dir.glob("*.jpg")) + list(input_dir.glob("*.JPG"))
    
    if not image_files:
        print(f"No JPG files found in {input_dir}")
        return
    
    print(f"\nProcessing {len(image_files)} chromosome images...")
    
    # Process each image
    for img_path in tqdm(image_files, desc="Enhancing contrast"):
        try:
            # Read image
            img = cv2.imread(str(img_path))
            if img is None:
                print(f"Could not read: {img_path}")
                continue
            
            # Enhance contrast
            enhanced = enhance_contrast(img, contrast_factor)
            
            # Save in the output directory
            output_path = output_dir / f"{img_path.stem}_enhanced.jpg"
            cv2.imwrite(str(output_path), enhanced)
            
        except Exception as e:
            print(f"Error processing {img_path}: {str(e)}")
    
    print(f"\n✅ Successfully enhanced images saved to: {output_dir}")

if __name__ == "__main__":
    # Input and output directories
    input_dir = r"C:\Users\safwe\Desktop\trueeee\detected\results\resized_segments"
    output_dir = r"C:\Users\safwe\Desktop\trueeee\detected\results\contrast_enhanced_segments"
    
    # Contrast enhancement factor
    CONTRAST_FACTOR = 1.5
    
    # Process the images
    process_images(input_dir, output_dir, contrast_factor=CONTRAST_FACTOR) 