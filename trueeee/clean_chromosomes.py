import cv2
import numpy as np
import os
from pathlib import Path
from tqdm import tqdm

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def clean_chromosome_image(image_path, output_path):
    """
    Clean a chromosome image by removing noise and keeping only the largest object
    """
    # Read image
    img = cv2.imread(str(image_path))
    if img is None:
        print(f"Could not read image: {image_path}")
        return False
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Apply Otsu's thresholding
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Find contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        print(f"No contours found in {image_path}")
        return False
    
    # Find the largest contour by area
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Create a mask for the largest contour
    mask = np.zeros_like(binary)
    cv2.drawContours(mask, [largest_contour], -1, (255), -1)
    
    # Apply morphological operations to smooth the mask
    kernel = np.ones((3,3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    
    # Create output image with white background (255 for all channels)
    result = np.full_like(img, 255)  # White background
    result[mask == 255] = img[mask == 255]  # Copy only the chromosome pixels
    
    # Crop to the bounding box of the largest contour
    x, y, w, h = cv2.boundingRect(largest_contour)
    
    # Add small padding
    padding = 2
    x = max(0, x - padding)
    y = max(0, y - padding)
    w = min(img.shape[1] - x, w + 2*padding)
    h = min(img.shape[0] - y, h + 2*padding)
    
    # Crop the result
    result = result[y:y+h, x:x+w]
    
    # Save the cleaned image
    cv2.imwrite(str(output_path), result)
    return True

def process_all_chromosomes(input_dir, output_dir):
    """
    Process all chromosome images in the input directory
    """
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    # Get all image files
    image_files = list(input_dir.glob("*.png"))
    
    if not image_files:
        print(f"No PNG files found in {input_dir}")
        return
    
    print(f"\nProcessing {len(image_files)} chromosome images...")
    
    # Process each image
    success_count = 0
    for img_path in tqdm(image_files):
        output_path = output_dir / img_path.name
        if clean_chromosome_image(img_path, output_path):
            success_count += 1
    
    print(f"\nSuccessfully processed {success_count} out of {len(image_files)} images")
    print(f"Cleaned images saved to: {output_dir}")

if __name__ == "__main__":
    # Input directory containing segmented chromosomes
    input_dir = r"C:\Users\safwe\Desktop\trueeee\detected\results\segments"
    
    # Output directory for cleaned chromosomes
    output_dir = config.CLEAN_DIR
    
    # Process all chromosomes
    process_all_chromosomes(input_dir, output_dir) 