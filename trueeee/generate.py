import os
import cv2
import numpy as np
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
import re

# Chromosomes in biological order
class_labels = [str(i) for i in range(1, 23)] + ['X', 'Y']

def extract_confidence(filename):
    match = re.search(r'conf([\d.]+)', filename)
    return float(match.group(1)) if match else 0.0

def create_karyotype_grid(base_dir, output_path, target_height=128):
    base_dir = Path(base_dir)
    selected_pairs = []

    for label in class_labels:
        folder = base_dir / label
        if not folder.exists():
            print(f"⚠️ Folder '{label}' not found, skipping.")
            continue

        images = list(folder.glob("*.png"))
        if not images:
            print(f"⚠️ No images in {folder}")
            continue

        # Sort by confidence (from filename)
        images.sort(key=lambda x: -extract_confidence(x.stem))

        best_two = images[:2]  # pick top 2 by confidence
        pair_imgs = []
        for img_path in best_two:
            img = cv2.imread(str(img_path))
            if img is None:
                print(f"⚠️ Couldn't read {img_path}")
                continue

            # Resize maintaining aspect ratio
            h, w = img.shape[:2]
            scale = target_height / h
            new_w = int(w * scale)
            resized = cv2.resize(img, (new_w, target_height), interpolation=cv2.INTER_AREA)
            pair_imgs.append(resized)

        if len(pair_imgs) == 2:
            # Equalize width by padding smaller image if needed
            w1, w2 = pair_imgs[0].shape[1], pair_imgs[1].shape[1]
            max_w = max(w1, w2)
            for i in range(2):
                if pair_imgs[i].shape[1] < max_w:
                    delta = max_w - pair_imgs[i].shape[1]
                    pair_imgs[i] = cv2.copyMakeBorder(pair_imgs[i], 0, 0, 0, delta, cv2.BORDER_CONSTANT, value=(255,255,255))
            pair = np.hstack(pair_imgs)
            selected_pairs.append((label, pair))

    if not selected_pairs:
        print("❌ No valid chromosome pairs found.")
        return

    # Grid layout
    cols = 6
    rows = 4
    spacing = 30
    label_height = 40

    max_pair_width = max(img.shape[1] for _, img in selected_pairs)

    canvas_width = spacing + cols * (max_pair_width + spacing)
    canvas_height = spacing + rows * (target_height + label_height + spacing)

    canvas = np.ones((canvas_height, canvas_width, 3), dtype=np.uint8) * 255

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.7
    thickness = 2
    font_color = (0, 0, 0)

    idx = 0
    for row in range(rows):
        for col in range(cols):
            if idx >= len(selected_pairs):
                break
            label, img = selected_pairs[idx]
            x = spacing + col * (max_pair_width + spacing)
            y = spacing + row * (target_height + label_height + spacing)

            canvas[y:y+target_height, x:x+img.shape[1]] = img

            text_size = cv2.getTextSize(label, font, font_scale, thickness)[0]
            text_x = x + (img.shape[1] - text_size[0]) // 2
            text_y = y + target_height + text_size[1] + 10
            cv2.putText(canvas, label, (text_x, text_y), font, font_scale, font_color, thickness, cv2.LINE_AA)

            idx += 1

    cv2.imwrite(str(output_path), canvas)
    print(f"\n✅ Karyotype grid saved at: {output_path}")

if __name__ == "__main__":
    classified_dir = str(config.DETECTED_DIR / "classified_yolo2" / "classified_vertical")
    output_grid_path = str(config.DETECTED_DIR / "classified_yolo2" / "classified_vertical" / "karyotype_grid.jpg")

    create_karyotype_grid(classified_dir, output_grid_path)
