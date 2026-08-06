import os
from PIL import Image
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def create_mirror_image(image_path):
    """
    Create a mirrored version of the image (symmetrical on the y-axis - horizontal flip)
    """
    try:
        # Open the image
        with Image.open(image_path) as img:
            # Create mirrored version (horizontal flip)
            mirrored_img = img.transpose(Image.FLIP_LEFT_RIGHT)
            
            # Get the original filename and extension
            original_filename = Path(image_path).stem
            extension = Path(image_path).suffix
            
            # Create new filename for mirrored image
            mirrored_filename = f"{original_filename}_mirrored{extension}"
            mirrored_path = os.path.join(os.path.dirname(image_path), mirrored_filename)
            
            # Save the mirrored image
            mirrored_img.save(mirrored_path)
            print(f"Created mirrored version: {mirrored_path}")
            
    except Exception as e:
        print(f"Error processing {image_path}: {str(e)}")

def process_directory(directory):
    """
    Process all images in the specified directory and its subdirectories
    """
    # Check if directory exists
    if not os.path.exists(directory):
        print(f"Directory does not exist: {directory}")
        print("Creating directory...")
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")
    
    print(f"Processing directory: {directory}")
    
    # Supported image extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    
    # Process all subdirectories
    for root, dirs, files in os.walk(directory):
        print(f"\nProcessing subdirectory: {root}")
        print(f"Found {len(files)} files in this directory")
        
        # Process all files in the current directory
        for file in files:
            if Path(file).suffix.lower() in image_extensions:
                image_path = os.path.join(root, file)
                print(f"Processing image: {image_path}")
                # Skip already mirrored images
                if not file.endswith('_mirrored' + Path(file).suffix):
                    create_mirror_image(image_path)
                else:
                    print(f"Skipping already mirrored image: {file}")

if __name__ == "__main__":
    # Base directory
    base_dir = str(config.TRUEEEE_DIR)
    
    # Create the full path
    target_dir = os.path.join(base_dir, "enhanced", "labeled_crops")
    
    # Process the directory
    process_directory(target_dir)
    
    print("\nMirror image creation complete!")
    print(f"Please check the directory: {target_dir}")
    print("You should see files with '_mirrored' in their names in each subdirectory") 