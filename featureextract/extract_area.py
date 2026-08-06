import numpy as np

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def extract_area(binary_image):
    """
    Calculate the total area (count of black pixels) in a binary image.
    
    Args:
        binary_image (numpy.ndarray): Binary image where 0 represents black pixels
        
    Returns:
        int: Total area (count of black pixels)
    """
    # Count black pixels (0 values)
    area = np.sum(binary_image == 0)
    return area 