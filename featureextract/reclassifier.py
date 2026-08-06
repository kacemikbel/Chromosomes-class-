import joblib
import numpy as np
from pathlib import Path
import cv2
from feature_extractor import extract_features
import shutil
import os

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def reclassify_images(input_dir, model_path):
    """
    Reclassifies images using the trained Random Forest model.
    """
    # Check if model file exists
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found at: {model_path}")
    
    print(f"Loading model from: {model_path}")
    print(f"Model file size: {os.path.getsize(model_path)} bytes")
    
    try:
        # Load the model using joblib
        model = joblib.load(model_path)
        print("Model loaded successfully!")
    except Exception as e:
        raise Exception(f"Failed to load model: {str(e)}\nPlease ensure the model file is not corrupted.")
    
    input_path = Path(input_dir)
    results = []
    
    # Process each chromosome folder
    for chrom_dir in input_path.iterdir():
        if not chrom_dir.is_dir():
            continue
            
        current_label = chrom_dir.name
        
        # Process each image in the folder
        for img_path in chrom_dir.glob('*_transparent.png'):
            try:
                # Extract features
                features = extract_features(str(img_path))
                
                # Predict using the model
                predicted_label = model.predict([features])[0]
                
                # Compare with current label
                is_correct = str(predicted_label) == current_label
                
                result = {
                    'image_path': str(img_path),
                    'current_label': current_label,
                    'predicted_label': str(predicted_label),
                    'is_correct': is_correct
                }
                
                results.append(result)
            except Exception as e:
                print(f"Error processing {img_path}: {str(e)}")
                continue
    
    return results

def move_misclassified_image(image_path, predicted_label, input_dir):
    """
    Moves a misclassified image to its correct folder.
    """
    src_path = Path(image_path)
    dst_dir = Path(input_dir) / str(predicted_label)
    dst_path = dst_dir / src_path.name
    
    # Create destination directory if it doesn't exist
    dst_dir.mkdir(exist_ok=True)
    
    # Move the file
    shutil.move(str(src_path), str(dst_path))
    
    return str(dst_path) 