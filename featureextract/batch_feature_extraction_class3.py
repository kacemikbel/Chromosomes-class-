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

def process_class3(dataset_dir, output_csv):
    records = []
    image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tif'}
    class3_dir = os.path.join(dataset_dir, '3')
    
    if not os.path.exists(class3_dir):
        print(f"Error: Directory {class3_dir} does not exist!")
        return
    
    for file in os.listdir(class3_dir):
        ext = Path(file).suffix.lower()
        if ext in image_extensions:
            image_path = os.path.join(class3_dir, file)
            try:
                area, skeleton_length, medial_axis_length, mean_width, max_width, compactness = extract_features(image_path)
                records.append([
                    image_path, '3', area, skeleton_length, medial_axis_length, mean_width, max_width, compactness
                ])
                print(f"Processed: {image_path}")
            except Exception as e:
                print(f"Error processing {image_path}: {e}")
    
    if not records:
        print("No images were processed!")
        return
    
    # Calculate statistics for class 3
    df = pd.DataFrame(records, columns=[
        'ImagePath', 'Label', 'Area', 'SkeletonLength', 'MedialAxisLength', 'MeanWidth', 'MaxWidth', 'Compactness'
    ])
    
    # Calculate mean and std for each feature
    stats = {
        'Label': '3',
        'Area_mean': df['Area'].mean(),
        'SkeletonLength_mean': df['SkeletonLength'].mean(),
        'MedialAxisLength_mean': df['MedialAxisLength'].mean(),
        'MeanWidth_mean': df['MeanWidth'].mean(),
        'MaxWidth_mean': df['MaxWidth'].mean(),
        'Compactness_mean': df['Compactness'].mean(),
        'Area_std': df['Area'].std(),
        'SkeletonLength_std': df['SkeletonLength'].std(),
        'MedialAxisLength_std': df['MedialAxisLength'].std(),
        'MeanWidth_std': df['MeanWidth'].std(),
        'MaxWidth_std': df['MaxWidth'].std(),
        'Compactness_std': df['Compactness'].std()
    }
    
    # Read the corrected CSV
    corrected_df = pd.read_csv('chromosome_class_profiles_corrected.csv')
    
    # Add the new class 3 data
    new_row = pd.DataFrame([stats])
    corrected_df = pd.concat([corrected_df, new_row], ignore_index=True)
    
    # Sort by Label to maintain order
    corrected_df = corrected_df.sort_values('Label')
    
    # Save the updated CSV
    corrected_df.to_csv(output_csv, index=False)
    print(f"\nUpdated {output_csv} with new class 3 statistics")

if __name__ == "__main__":
    dataset_dir = r"C:\Users\safwe\Desktop\featureextract\augmented"
    output_csv = "chromosome_class_profiles_corrected.csv"
    process_class3(dataset_dir, output_csv) 