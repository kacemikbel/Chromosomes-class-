import cv2
import numpy as np
from skimage.morphology import skeletonize
import matplotlib.pyplot as plt
import os

# === Load the image
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

path = r"C:\Users\safwe\Desktop\HackJoy\analysis\chromosome_3.png"
img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)

# === Threshold to binary
_, binary = cv2.threshold(img, 10, 255, cv2.THRESH_BINARY)

# === Convert to boolean for skeletonize
binary_bool = binary > 0

# === Skeletonize
skeleton = skeletonize(binary_bool).astype(np.uint8) * 255

# === Save and display
out_path = os.path.join(os.path.dirname(path), "skeleton_chromosome_3.png")
cv2.imwrite(out_path, skeleton)

plt.figure(figsize=(10, 5))
plt.subplot(1, 2, 1)
plt.imshow(binary, cmap='gray')
plt.title("Binary Image")

plt.subplot(1, 2, 2)
plt.imshow(skeleton, cmap='gray')
plt.title("Skeleton")
plt.show()

print(f"✅ Skeleton saved to: {out_path}")
