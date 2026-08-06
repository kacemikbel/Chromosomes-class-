import os
import cv2
import numpy as np
import pandas as pd
from pathlib import Path
from preprocess import preprocess_image
from skimage.morphology import medial_axis, skeletonize

import sys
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
    return area, skeleton_length, medial_axis_length, mean_width, max_width, compactness

def process_dataset(dataset_dir, output_csv):
    records = []
    image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tif'}
    for root, dirs, files in os.walk(dataset_dir):
        for file in files:
            ext = Path(file).suffix.lower()
            if ext in image_extensions:
                image_path = os.path.join(root, file)
                label = Path(root).name
                try:
                    area, skeleton_length, medial_axis_length, mean_width, max_width, compactness = extract_features(image_path)
                    records.append([
                        image_path, label, area, skeleton_length, medial_axis_length, mean_width, max_width, compactness
                    ])
                    print(f"Processed: {image_path}")
                except Exception as e:
                    print(f"Error processing {image_path}: {e}")
    df = pd.DataFrame(records, columns=[
        'ImagePath', 'Label', 'Area', 'SkeletonLength', 'MedialAxisLength', 'MeanWidth', 'MaxWidth', 'Compactness'
    ])
    df.to_csv(output_csv, index=False)
    print(f"\nSaved features to {output_csv}")

if __name__ == "__main__":
    dataset_dir = r"C:\Users\safwe\Desktop\featureextract\augmented"
    output_csv = "chromosome_features.csv"
    process_dataset(dataset_dir, output_csv) 