import cv2
import numpy as np
from skimage.morphology import remove_small_objects, remove_small_holes, label
from scipy.ndimage import binary_fill_holes

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def preprocess_image(path, min_size=100):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    img = cv2.equalizeHist(img)
    blurred = cv2.GaussianBlur(img, (5, 5), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    # Convert to boolean for cleaning
    mask = binary > 0
    # Fill holes
    mask = binary_fill_holes(mask)
    # Remove small objects
    mask = remove_small_objects(mask, min_size=min_size)
    # Remove small holes
    mask = remove_small_holes(mask, area_threshold=64)
    # Keep only the largest object
    labels = label(mask)
    if labels.max() > 0:
        largest = (labels == np.argmax(np.bincount(labels.flat)[1:]) + 1)
        mask = largest
    cleaned = (mask * 255).astype(np.uint8)
    return img, cleaned

def preprocess_binary_image(path, min_size=100):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    # Chromosome is black (0), background is white (255)
    mask = (img == 0)
    mask = binary_fill_holes(mask)
    mask = remove_small_objects(mask, min_size=min_size)
    mask = remove_small_holes(mask, area_threshold=64)
    labels = label(mask)
    if labels.max() > 0:
        largest = (labels == np.argmax(np.bincount(labels.flat)[1:]) + 1)
        mask = largest
    cleaned = (mask * 255).astype(np.uint8)
    return img, cleaned 