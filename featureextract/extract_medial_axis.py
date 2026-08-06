import numpy as np
from skimage.morphology import medial_axis
from scipy import ndimage as ndi

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def extract_medial_axis_and_width(binary_image):
    """
    Extract the medial axis and compute the local width profile for a binary image.
    Args:
        binary_image (np.ndarray): 0 = chromosome, 255 = background
    Returns:
        medial_axis_img (np.ndarray): Boolean image of the medial axis
        width_profile (list of float): List of local widths at each medial axis pixel
        coords (list of tuple): List of (row, col) coordinates of medial axis pixels
    """
    chromosome = binary_image == 0
    medial_axis_img, distance = medial_axis(chromosome, return_distance=True)
    coords = np.column_stack(np.where(medial_axis_img))
    # Local width at each medial axis pixel is 2 * distance transform value
    width_profile = [2 * distance[r, c] for r, c in coords]
    return medial_axis_img, width_profile, coords

def width_statistics(width_profile):
    if not width_profile:
        return 0, 0, 0
    return float(np.mean(width_profile)), float(np.min(width_profile)), float(np.max(width_profile)) 