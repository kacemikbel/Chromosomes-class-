from segment_anything import sam_model_registry, SamAutomaticMaskGenerator
import cv2
import os
from PIL import Image
import numpy as np

# === Configuration ===
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

model_type = "vit_h"
checkpoint = str(config.SAM_CHECKPOINT)
image_path = r"C:\Users\safwe\Desktop\HackJoy\analysis\chromosome_21.png"
output_dir = r"C:\Users\safwe\Desktop\HackJoy\analysis"
target_size = 192

os.makedirs(output_dir, exist_ok=True)

# === Convert JPG to PNG for lossless use
image_name = os.path.splitext(os.path.basename(image_path))[0]
png_image_path = os.path.join(output_dir, f"{image_name}.png")
if not os.path.exists(png_image_path):
    raw = cv2.imread(image_path)
    if raw is None:
        raise FileNotFoundError(f"❌ Could not read: {image_path}")
    cv2.imwrite(png_image_path, raw)
    print(f"🔄 Converted to PNG: {png_image_path}")

# === Load grayscale image (preserve texture)
# === Load SAM model ===
sam = sam_model_registry[model_type](checkpoint=checkpoint)
sam.to("cuda")  # Use "cpu" if no GPU

# === Load image ===
image = cv2.imread(image_path)
if image is None:
    raise FileNotFoundError(f"❌ Could not read image at {image_path}")
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# === Generate masks with SAM ===
mask_generator = SamAutomaticMaskGenerator(
    model=sam,
    min_mask_region_area=500  # filters tiny detections
)
masks = mask_generator.generate(image)
print(f"✅ Found {len(masks)} masks.")

# === Process masks ===
saved = 0
for i, mask_dict in enumerate(masks):
    if mask_dict["area"] < 500:
        continue

    # Create proper 3-channel binary mask
    binary_mask = mask_dict["segmentation"].astype("uint8")
    mask_3ch = np.repeat(binary_mask[:, :, np.newaxis], 3, axis=2)

    # Apply the mask to isolate the chromosome
    masked_image = image * mask_3ch

    # Crop the masked region using bounding box
    x, y, w, h = map(int, mask_dict["bbox"])
    crop = masked_image[y:y+h, x:x+w]

    # Center the crop on a black square canvas
    h_crop, w_crop = crop.shape[:2]
    size = max(h_crop, w_crop)
    square = np.zeros((size, size, 3), dtype=np.uint8)
    y_offset = (size - h_crop) // 2
    x_offset = (size - w_crop) // 2
    square[y_offset:y_offset + h_crop, x_offset:x_offset + w_crop] = crop

    # Resize final image to target size
    final = cv2.resize(square, (target_size, target_size), interpolation=cv2.INTER_CUBIC)

    # Save result
    out_path = os.path.join(output_dir, f"chromosome_{saved+1}.png")
    Image.fromarray(final).save(out_path)
    saved = 1
    break

print(f"✅ Saved {saved} clean chromosome crops to:\n{output_dir}")
