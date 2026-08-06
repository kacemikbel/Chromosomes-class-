import os
from PIL import Image, ImageEnhance
from pathlib import Path
from image_config import CONTRAST_FACTOR, ENHANCED_FOLDER

def enhance_contrast(image_path, output_path, factor=CONTRAST_FACTOR):
    """
    Enhance the contrast of an image by a given factor.
    factor > 1 increases contrast, factor < 1 decreases contrast
    """
    try:
        # Open the image
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Create enhancer
            enhancer = ImageEnhance.Contrast(img)
            
            # Enhance contrast
            enhanced_img = enhancer.enhance(factor)
            
            # Save the enhanced image to the new location
            enhanced_img.save(output_path)
            print(f"Enhanced contrast for: {image_path} -> {output_path}")
            
    except Exception as e:
        print(f"Error processing {image_path}: {str(e)}")

def process_directory(directory, factor=CONTRAST_FACTOR):
    """
    Recursively process all images in a directory and its subdirectories
    """
    # Supported image extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    
    # Create enhanced directory if it doesn't exist
    enhanced_dir = os.path.join(directory, ENHANCED_FOLDER)
    os.makedirs(enhanced_dir, exist_ok=True)
    
    # Walk through all directories
    for root, _, files in os.walk(directory):
        for file in files:
            # Check if file is an image
            if Path(file).suffix.lower() in image_extensions:
                image_path = os.path.join(root, file)
                
                # Create relative path for the enhanced version
                rel_path = os.path.relpath(root, directory)
                enhanced_subdir = os.path.join(enhanced_dir, rel_path)
                os.makedirs(enhanced_subdir, exist_ok=True)
                
                # Create output path
                output_path = os.path.join(enhanced_subdir, file)
                
                # Skip if the file is already in the enhanced directory
                if not image_path.startswith(enhanced_dir):
                    enhance_contrast(image_path, output_path, factor)

if __name__ == "__main__":
    # Get the current directory
    current_dir = os.getcwd()
    
    # Process all images in the current directory and subdirectories
    process_directory(current_dir)
    
    print("Image contrast enhancement complete!")
    print(f"Enhanced images have been saved in the '{ENHANCED_FOLDER}' folder")
    print(f"Contrast factor used: {CONTRAST_FACTOR}") 