import cv2
import numpy as np

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def extract_compactness(binary_image):
    """
    Calculate the compactness score of a binary image.
    
    Args:
        binary_image (numpy.ndarray): Binary image where 0 represents black chromosome
                                     and 255 represents white background
        
    Returns:
        float: Compactness score
    """
    # Find contours (cv2 expects white objects on black background)
    contours, _ = cv2.findContours(
        binary_image,  # Already in correct format (0 for chromosome, 255 for background)
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    
    if not contours:
        return 0.0
    
    # Get the largest contour
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Calculate area and perimeter
    area = cv2.contourArea(largest_contour)
    perimeter = cv2.arcLength(largest_contour, True)
    
    # Calculate compactness
    if perimeter > 0:
        compactness = (4 * np.pi * area) / (perimeter * perimeter)
    else:
        compactness = 0.0
        
    return compactness 