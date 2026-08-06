import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import argparse

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def process_directory(input_folder, output_folder):
    # Create output folder
    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)
    
    # Process each chromosome folder
    for chrom_folder in os.listdir(input_folder):
        chrom_dir = Path(input_folder) / chrom_folder
        if not chrom_dir.is_dir():
            continue
            
        # Create output chromosome folder
        output_chrom_dir = output_folder / chrom_folder
        output_chrom_dir.mkdir(exist_ok=True)
        
        # Process each image in the chromosome folder
        for img_file in os.listdir(chrom_dir):
            if not img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
                
            input_path = chrom_dir / img_file
            output_path = output_chrom_dir / f"{img_file.replace('.png', '')}_transparent.png"
            
            # Read image
            img = cv2.imread(str(input_path))
            if img is None:
                print(f"⚠️ Failed to read: {input_path}")
                continue
                
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Threshold to get binary mask
            _, binary = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Create mask
            mask = np.zeros_like(gray)
            cv2.drawContours(mask, contours, -1, 255, -1)
            
            # Convert to RGBA
            rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
            
            # Set alpha channel based on mask
            rgba[:, :, 3] = mask
            
            # Save as PNG with transparency
            cv2.imwrite(str(output_path), rgba)
            print(f"✅ Processed: {input_path} → {output_path}")

def main():
    parser = argparse.ArgumentParser(description='Make chromosome images transparent')
    parser.add_argument('--input_dir', type=str, help='Input directory containing classified chromosomes')
    parser.add_argument('--output_dir', type=str, help='Output directory for transparent chromosomes')
    args = parser.parse_args()

    if args.input_dir and args.output_dir:
        # Process specific directories
        process_directory(args.input_dir, args.output_dir)
    else:
        # Legacy behavior: process all folders
        results_root = config.DESKTOP_RESULTS_DIR
        for image_folder in os.listdir(results_root):
            image_folder_path = results_root / image_folder
            if not image_folder_path.is_dir():
                continue
            
            input_folder = image_folder_path / "classified_ready_to_make_transparent"
            output_folder = image_folder_path / "ready_to_display"
            
            if not input_folder.is_dir():
                continue
                
            process_directory(input_folder, output_folder)

    print("✅ All images processed successfully!")

if __name__ == "__main__":
    main() 