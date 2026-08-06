import cv2
import numpy as np
from pathlib import Path
from skimage.morphology import medial_axis, skeletonize
from preprocess import preprocess_image

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def calculate_compactness(mask):
    mask_uint8 = (mask * 255).astype(np.uint8)
    contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)
    perimeter = cv2.arcLength(largest, True)
    if perimeter == 0:
        return 0.0
    compactness = (4 * np.pi * area) / (perimeter * perimeter)
    return compactness

def extract_features(image_path):
    """
    Extracts features from a chromosome image using the same features as the training data.
    Returns exactly 6 features in the order:
    1. area
    2. skeleton_length
    3. medial_axis
    4. mean_width
    5. max_width
    6. compactness
    """
    # Preprocess the image
    original, cleaned_mask = preprocess_image(str(image_path))
    mask = cleaned_mask > 0
    
    # Area
    area = np.count_nonzero(mask)
    
    # Skeleton
    skeleton = skeletonize(mask)
    skeleton_length = np.count_nonzero(skeleton)
    
    # Medial axis
    medial_axis_img, distance = medial_axis(mask, return_distance=True)
    medial_axis_length = np.count_nonzero(medial_axis_img)
    coords = np.column_stack(np.where(medial_axis_img))
    width_profile = [2 * distance[r, c] for r, c in coords]
    mean_width = float(np.mean(width_profile)) if width_profile else 0
    max_width = float(np.max(width_profile)) if width_profile else 0
    
    # Compactness
    compactness = calculate_compactness(mask)
    
    # Return exactly 6 features in the same order as training data
    return np.array([
        area,           # 1. area
        skeleton_length,# 2. skeleton_length
        medial_axis_length, # 3. medial_axis
        mean_width,     # 4. mean_width
        max_width,      # 5. max_width
        compactness     # 6. compactness
    ]) 