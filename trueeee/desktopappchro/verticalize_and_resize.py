import cv2
import numpy as np
import os
from scipy.ndimage import rotate
from sklearn.decomposition import PCA

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

def verticalize_img(grayscale_img):
    print(f"Input image shape: {grayscale_img.shape}")
    _, binary = cv2.threshold(grayscale_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    coords = np.column_stack(np.where(binary > 0))
    if coords.shape[0] < 5:
        raise ValueError("Too few points for PCA.")
    pca = PCA(n_components=2).fit(coords)
    angle_rad = np.arctan2(*pca.components_[0])
    angle_deg = np.rad2deg(angle_rad)
    print(f"PCA angle: {angle_deg}")

    if abs(angle_deg) < 45:
        angle_deg -= 90
    elif angle_deg > 90:
        angle_deg -= 180
    elif angle_deg < -90:
        angle_deg += 180
    print(f"Final rotation angle: {angle_deg}")

    rotated = rotate(grayscale_img, angle_deg, reshape=True, cval=255)
    print(f"Rotated image shape: {rotated.shape}")
    return rotated

def autocrop(img, tol=10):
    mask = img < (255 - tol)
    if not mask.any():
        return img
    coords = np.argwhere(mask)
    y0, x0 = coords.min(axis=0)
    y1, x1 = coords.max(axis=0) + 1
    cropped = img[y0:y1, x0:x1]
    print(f"Cropped image shape: {cropped.shape}")
    return cropped

def resize_with_padding(img, target_size=128):
    h, w = img.shape[:2]
    print(f"Resizing image from {h}x{w} to {target_size}x{target_size}")
    if h > target_size or w > target_size:
        raise ValueError("Image is too large to fit without resizing.")
    padded = np.ones((target_size, target_size), dtype=np.uint8) * 255
    y_offset = (target_size - h) // 2
    x_offset = (target_size - w) // 2
    padded[y_offset:y_offset + h, x_offset:x_offset + w] = img
    return padded

def flip_if_upside_down(img):
    h = img.shape[0]
    top_half = img[:h // 2, :]
    bottom_half = img[h // 2:, :]
    top_sum = np.sum(top_half)
    bottom_sum = np.sum(bottom_half)
    print(f"Top half sum: {top_sum}, Bottom half sum: {bottom_sum}")
    if top_sum < bottom_sum:
        print("Flipping image 180 degrees")
        img = rotate(img, 180, reshape=False, cval=255)
    return img

# === Input and Output paths ===
results_root = r"C:/Users/safwe/Desktop/desktopappchro/results"

for image_folder in os.listdir(results_root):
    image_folder_path = os.path.join(results_root, image_folder)
    if not os.path.isdir(image_folder_path):
        continue
    segments_folder = os.path.join(image_folder_path, "segments")
    output_folder = os.path.join(image_folder_path, "ready_to_classify")
    os.makedirs(output_folder, exist_ok=True)
    if not os.path.isdir(segments_folder):
        continue
    print(f"\nProcessing folder: {segments_folder}")
    for file in os.listdir(segments_folder):
        if not file.lower().endswith((".png", ".jpg", ".jpeg")):
            continue
        input_path = os.path.join(segments_folder, file)
        output_path = os.path.join(output_folder, file)
        print(f"\nProcessing file: {file}")
        try:
            img = cv2.imread(input_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                print(f"⚠️ Failed to read: {input_path}")
                continue
            print(f"Successfully read image: {input_path}")
            
            rotated = verticalize_img(img)
            cropped = autocrop(rotated)
            
            if cropped.shape[1] > cropped.shape[0]:
                print("Rotating 90 degrees (width > height)")
                cropped = rotate(cropped, 90, reshape=True, cval=255)
            
            corrected = flip_if_upside_down(cropped)
            final_img = resize_with_padding(corrected, target_size=128)
            
            cv2.imwrite(output_path, final_img)
            print(f"✅ Processed: {input_path} → {output_path}")
        except Exception as e:
            print(f"❌ Error processing {input_path}: {e}")
            import traceback
            traceback.print_exc() 