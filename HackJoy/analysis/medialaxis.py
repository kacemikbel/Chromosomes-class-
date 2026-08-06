import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage.morphology import medial_axis
from scipy.ndimage import gaussian_filter1d
from scipy.signal import argrelmin
import pandas as pd
import os

# === Load and preprocess image
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

path = r"C:\Users\safwe\Desktop\HackJoy\analysis\chromosome_33.png"
img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
_, binary = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
binary = binary > 0

# === Compute medial axis and distance transform
skeleton, distance = medial_axis(binary, return_distance=True)
skeleton_coords = np.column_stack(np.where(skeleton))
widths = distance[skeleton_coords[:, 0], skeleton_coords[:, 1]] * 2
smoothed = gaussian_filter1d(widths, sigma=4)

# === Find centromere
minima = argrelmin(smoothed)[0]
valid_minima = [i for i in minima if 0.1 * len(smoothed) < i < 0.9 * len(smoothed)]
centromere_index = min(valid_minima, key=lambda x: abs(x - len(smoothed)//2)) if valid_minima else np.argmin(smoothed)

# === Skeleton arc length
arc_length = sum(np.linalg.norm(skeleton_coords[i] - skeleton_coords[i - 1]) for i in range(1, len(skeleton_coords)))

# === Arm lengths (precise arc length before and after centromere)
def compute_segment_length(coords, start, end):
    segment = coords[start:end+1]
    return sum(np.linalg.norm(segment[i] - segment[i - 1]) for i in range(1, len(segment)))

short_arm_len = compute_segment_length(skeleton_coords, 0, centromere_index)
long_arm_len = compute_segment_length(skeleton_coords, centromere_index, len(skeleton_coords)-1)
arm_length_ratio = short_arm_len / long_arm_len if long_arm_len > 0 else 0
centromere_position_ratio = short_arm_len / arc_length if arc_length > 0 else 0

# === Contour features
binary_uint8 = (binary * 255).astype(np.uint8)
contours, _ = cv2.findContours(binary_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

if contours:
    main_contour = max(contours, key=cv2.contourArea)
    contour_area = cv2.contourArea(main_contour)
    perimeter = cv2.arcLength(main_contour, True)
    x, y, w, h = cv2.boundingRect(main_contour)
    aspect_ratio = w / h if h > 0 else 0
else:
    contour_area = perimeter = aspect_ratio = 0

# === Banding pattern intensity contrast
intensities = img[skeleton_coords[:, 0], skeleton_coords[:, 1]]
banding_contrast = np.std(intensities)

# === Prepare CSV
image_name = os.path.basename(path)
df = pd.DataFrame({
    "image_name": [image_name] * len(smoothed),
    "skeleton_index": np.arange(len(smoothed)),
    "width": smoothed,
    "is_centromere": [i == centromere_index for i in range(len(smoothed))],
    "total_length": [arc_length] * len(smoothed),
    "contour_area": [contour_area] * len(smoothed),
    "aspect_ratio": [aspect_ratio] * len(smoothed),
    "perimeter": [perimeter] * len(smoothed),
    "centromere_position_ratio": [centromere_position_ratio] * len(smoothed),
    "short_arm_length": [short_arm_len] * len(smoothed),
    "long_arm_length": [long_arm_len] * len(smoothed),
    "arm_length_ratio": [arm_length_ratio] * len(smoothed),
    "banding_contrast": [banding_contrast] * len(smoothed),
})

# === Save CSV
csv_path = os.path.splitext(path)[0] + "_features.csv"
df.to_csv(csv_path, index=False)
print(f"✅ Features saved to:\n{csv_path}")

# === Plotting
fig, axs = plt.subplots(1, 4, figsize=(16, 4))
axs[0].imshow(binary, cmap='gray')
axs[0].set_title("Binary Mask")

axs[1].imshow(skeleton, cmap='gray')
axs[1].plot(skeleton_coords[:, 1], skeleton_coords[:, 0], 'w.', markersize=0.5)
axs[1].set_title("Medial Axis")

axs[2].imshow(distance, cmap='hot')
axs[2].plot(skeleton_coords[:, 1], skeleton_coords[:, 0], 'y.', markersize=0.5)
axs[2].set_title("Medial Axis Distance")

axs[3].plot(smoothed, label='Width Profile')
axs[3].axvline(centromere_index, color='red', linestyle='--', label='Centromere')
axs[3].set_title("Estimated Width")
axs[3].set_xlabel("Skeleton Index")
axs[3].set_ylabel("Width (px)")
axs[3].legend()

plt.tight_layout()
plt.show()
