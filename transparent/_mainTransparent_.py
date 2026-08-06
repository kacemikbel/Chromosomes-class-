import os
import cv2
import numpy as np
import torch
from pathlib import Path
from segment_anything import sam_model_registry, SamPredictor

# === CONFIG ===
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

input_folder = r"C:\Users\safwe\Desktop\transparent\verticalised after detection"
output_mask_folder = r"C:\Users\safwe\Desktop\transparent\sam_masks"
output_transparent_folder = r"C:\Users\safwe\Desktop\transparent\transparent_chromosomes"
checkpoint_path = r"C:\Users\safwe\Desktop\HackJoy\segment_anything\segment_anything\sam_vit_h_4b8939.pth"
model_type = "vit_h"

# === SETUP OUTPUT FOLDERS ===
os.makedirs(output_mask_folder, exist_ok=True)
os.makedirs(output_transparent_folder, exist_ok=True)

# === Load SAM
sam = sam_model_registry[model_type](checkpoint=checkpoint_path)
sam.to(device="cuda" if torch.cuda.is_available() else "cpu")
predictor = SamPredictor(sam)

# === Process all images
for filename in os.listdir(input_folder):
    if not filename.lower().endswith(".png"):
        continue

    image_path = os.path.join(input_folder, filename)
    image = cv2.imread(image_path)
    if image is None:
        print(f"⚠️ Skipping unreadable image: {filename}")
        continue

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    predictor.set_image(image_rgb)

    h, w = image.shape[:2]
    input_point = np.array([[w // 2, h // 2]])
    input_label = np.array([1])

    # === Predict mask
    masks, scores, _ = predictor.predict(
        point_coords=input_point,
        point_labels=input_label,
        multimask_output=True,
    )

    best_mask = masks[np.argmax(scores)]
    binary_mask = (best_mask.astype(np.uint8)) * 255

    # === Auto-invert if needed
    white_area = np.sum(binary_mask == 255)
    black_area = np.sum(binary_mask == 0)
    if white_area > black_area:
        binary_mask = cv2.bitwise_not(binary_mask)

    # === Save binary mask
    mask_output_path = os.path.join(output_mask_folder, f"{Path(filename).stem}_mask.png")
    cv2.imwrite(mask_output_path, binary_mask)

    # === Create transparent image
    _, binary_alpha = cv2.threshold(binary_mask, 127, 255, cv2.THRESH_BINARY)
    b, g, r = cv2.split(image)
    rgba = cv2.merge((b, g, r, binary_alpha))

    # === Save transparent image
    transparent_output_path = os.path.join(output_transparent_folder, f"{Path(filename).stem}_transparent.png")
    cv2.imwrite(transparent_output_path, rgba)

    print(f"✅ Processed: {filename}")

print("🎉 All chromosomes processed successfully.")
