import argparse
from ultralytics import YOLO
import cv2
import os
import numpy as np
from pathlib import Path
import torch
from segment_anything import sam_model_registry, SamPredictor
from PIL import Image

# === CONFIG SAM
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

model_type = "vit_h"
sam_checkpoint = rstr(config.SAM_CHECKPOINT)
device = "cuda" if torch.cuda.is_available() else "cpu"

# === Load SAM predictor
sam = sam_model_registry[model_type](checkpoint=sam_checkpoint)
sam.to(device)
predictor = SamPredictor(sam)

def detect_and_segment_chromosomes(image_path, output_dir=None):
    # Always use the fixed results path
    results_root = Path(r"C:/Users/safwe/Desktop/desktopappchro/results")
    results_root.mkdir(exist_ok=True)
    image_name = Path(image_path).stem
    image_output_dir = results_root / image_name
    image_output_dir.mkdir(exist_ok=True)

    model_path = r"C:/Users/safwe/Desktop/trueeee/object detection/yolov8_chromosomes_v2/refined_training/weights/best.pt"
    if not os.path.exists(model_path):
        print(f"❌ YOLOv8 model not found at {model_path}")
        return

    model = YOLO(model_path)

    # Run YOLOv8 detection
    print(f"🔍 Processing image: {image_path}")
    results = model.predict(source=image_path, conf=0.25, save=False, retina_masks=False, verbose=False)

    if len(results) == 0:
        print("⚠️ No results found.")
        return

    result = results[0]
    image_bgr = cv2.imread(image_path)
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

    # Set image for SAM
    predictor.set_image(image_rgb)

    sam_segments_dir = image_output_dir / "segments"
    sam_segments_dir.mkdir(parents=True, exist_ok=True)

    print("\n🔬 Refining each YOLO detection with SAM...")
    for i, box in enumerate(result.boxes.xyxy):
        box = box.cpu().numpy().astype(int)
        x1, y1, x2, y2 = box

        # Draw YOLO bounding box and label
        cv2.rectangle(image_bgr, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(image_bgr, f"Chr {i+1}", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Predict SAM mask
        input_box = np.array([x1, y1, x2, y2])
        masks, scores, _ = predictor.predict(box=input_box[None, :], multimask_output=False)
        mask = masks[0]

        # Overlay SAM contour on original image
        mask_uint8 = (mask * 255).astype(np.uint8)
        contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(image_bgr, contours, -1, (255, 0, 0), 2)  # Blue SAM contour

        # Crop tightly around SAM mask
        ys, xs = np.where(mask)
        if len(xs) == 0 or len(ys) == 0:
            continue
        xmin, xmax = max(xs.min(), 0), min(xs.max(), gray.shape[1])
        ymin, ymax = max(ys.min(), 0), min(ys.max(), gray.shape[0])

        white_bg = np.ones_like(image_rgb, dtype=np.uint8) * 255
        white_masked = np.where(mask[:, :, None], image_rgb, white_bg)
        tight_crop = white_masked[ymin:ymax+1, xmin:xmax+1]

        if tight_crop.size == 0:
            continue

        # Save cropped segment
        out_path = sam_segments_dir / f"chromosome_{i+1}.png"
        Image.fromarray(tight_crop).save(out_path)

    # === Evaluate the chromosome count ===
    num_detected = len(result.boxes)
    print(f"\n🧮 Total chromosomes detected: {num_detected}")
    if num_detected == 46:
        print("✅ Chromosome count is normal (46) — no numerical abnormalities detected.")
    else:
        print("⚠️ Chromosome count anomaly detected! Abnormal number of chromosomes.")

    # === Save final annotated image ===
    boxed_output_path = image_output_dir / "full_image_with_boxes_and_contours.png"
    cv2.imwrite(str(boxed_output_path), image_bgr)
    print(f"🖼️ Image with boxes + SAM contours saved to: {boxed_output_path}")
    print(f"✅ All chromosome crops saved to: {sam_segments_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=str, required=True, help="Path to input image")
    parser.add_argument("--output", type=str, required=False, help="Output directory (not used, for compatibility)")
    args = parser.parse_args()
    detect_and_segment_chromosomes(args.image, args.output) 