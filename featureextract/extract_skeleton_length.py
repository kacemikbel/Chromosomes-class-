from skimage.morphology import skeletonize
import numpy as np

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def extract_skeleton_length(binary_image):
    """
    Calculate the skeleton length of a binary image.
    
    Args:
        binary_image (numpy.ndarray): Binary image where 0 represents black chromosome
                                     and 255 represents white background
        
    Returns:
        int: Number of pixels in the skeleton
    """
    # Convert to boolean where True represents the chromosome
    chromosome = binary_image == 0
    
    # Extract skeleton
    skeleton = skeletonize(chromosome)
    
    # Count skeleton pixels
    skeleton_length = np.sum(skeleton)
    
    return skeleton_length 