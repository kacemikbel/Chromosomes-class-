from ultralytics import YOLO
from pathlib import Path
from PIL import Image
import shutil
from collections import defaultdict, Counter
import os

# === Paths
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

results_root = Path(r"C:/Users/safwe/Desktop/desktopappchro/results")
model_path = rstr(config.BEST_PT)

# === Load YOLOv8 classifier
model = YOLO(model_path)
print("✅ Model loaded.")

# === Process each image folder ===
for image_folder in os.listdir(results_root):
    image_folder_path = results_root / image_folder
    if not image_folder_path.is_dir():
        continue
    input_folder = os.path.join(image_folder_path, "ready_to_classify")
    output_folder = Path(image_folder_path) / "classified_ready_to_make_transparent"
    input_folder = Path(input_folder)
    if not input_folder.is_dir():
        continue
    # === Track class counts
    class_counts = defaultdict(int)
    image_paths = list(input_folder.glob("*.png"))
    for img_path in image_paths:
        orig_img = Image.open(img_path).convert("RGB")
        angles = [0, 90, 180, 270]
        predictions = []
        for angle in angles:
            rotated_img = orig_img.rotate(angle, expand=True)
            result = model(rotated_img, verbose=False)[0]
            pred_idx = result.probs.top1
            class_name = model.names[pred_idx]
            predictions.append(class_name)
        # Take the most frequent prediction
        final_class = Counter(predictions).most_common(1)[0][0]
        class_counts[final_class] += 1
        print(f"{img_path.name} → 🧬 {final_class} (voted from: {predictions})")
        # Save image with a/b naming format
        class_folder = output_folder / final_class
        class_folder.mkdir(parents=True, exist_ok=True)
        suffix = chr(ord('a') + class_counts[final_class] - 1)  # a, b, c...
        new_name = f"{final_class}{suffix}{img_path.suffix}"
        shutil.copy(img_path, class_folder / new_name)
    # === Post-analysis summary
    print(f"\n📊 Classification Summary for {image_folder}:")
    for cls in sorted(class_counts.keys(), key=lambda x: int(x) if x.isdigit() else 99):
        print(f"Found {class_counts[cls]} → {cls}")
    # === Check expected chromosomes
    expected_chroms = [str(i) for i in range(1, 23)]
    sex_chroms = [k for k in class_counts if k in ['X', 'Y']]
    missing = [c for c in expected_chroms if c not in class_counts]
    if missing:
        print("\n⚠️ Missing chromosomes:", ', '.join(missing))
    else:
        print("\n✅ All autosomal chromosomes 1–22 are present")
    # === Sex analysis
    if sex_chroms == ['X'] and class_counts['X'] == 2:
        print("🧬 Sex: XX")
    elif 'X' in sex_chroms and 'Y' in sex_chroms:
        print("🧬 Sex: XY")
    else:
        print("⚠️ Sex chromosomes unclear:", sex_chroms)
    # === Total count
    total_chroms = sum(class_counts.values())
    print(f"\n🧮 Total chromosomes detected: {total_chroms}")
    if total_chroms == 46:
        print("✅ Diagnosis: Healthy (46 chromosomes)")
    else:
        print("⚠️ Diagnosis: Numerical anomaly detected")
        print("Detected chromosome distribution:")
        for cls, count in sorted(class_counts.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 99):
            print(f"  → {cls}: {count}") 