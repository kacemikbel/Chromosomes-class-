import os
import cv2
import shutil
from pathlib import Path
import numpy as np
from ultralytics import YOLO

# === Mapping from YOLO class ID to real chromosome label
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

CLASS_ID_TO_FOLDER = {
    0: '1', 1: '2', 2: '3', 3: '4', 4: '5', 5: '6',
    6: '7', 7: '8', 8: '9', 9: '10', 10: '11', 11: '12',
    12: '13', 13: '14', 14: '15', 15: '16', 16: '17', 17: '18',
    18: '19', 19: '20', 20: '21', 21: '22', 22: 'X', 23: 'Y'
}

def verify_model_path():
    model_path = Path(config.TRAIN3_WEIGHTS)
    if not model_path.exists():
        raise FileNotFoundError(f"❌ Model file not found at: {model_path}")
    return model_path

def get_image_files(directory):
    return list(Path(directory).glob("*.png"))

def rotate_image(img, angle):
    h, w = img.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(img, M, (w, h), borderValue=(255, 255, 255))

def predict_single_image_array(img_array, model):
    img_rgb = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)
    results = model.predict(img_rgb, verbose=False)
    if not results or not results[0].boxes or len(results[0].boxes) == 0:
        return None, 0.0
    box = results[0].boxes[0]
    cls_id = int(box.cls.cpu().numpy()[0])
    conf = float(box.conf.cpu().numpy()[0])
    return cls_id, conf

def classify_resized_images(model):
    resized_dir = Path(config.RESIZED_DIR)
    classified_dir = Path(r"C:\Users\safwe\Desktop\trueeee\detected\resized\classified")

    os.makedirs(classified_dir, exist_ok=True)
    image_files = get_image_files(resized_dir)

    if not image_files:
        print(f"⚠️ No resized .jpg images found in: {resized_dir}")
        return

    print(f"\n🔍 Found {len(image_files)} images to classify...")

    rotation_angles = list(range(0, 360, 10))

    for img_path in image_files:
        try:
            img = cv2.imread(str(img_path))
            if img is None:
                print(f"⚠️ Could not read image: {img_path.name}")
                continue

            best_conf = 0.0
            best_cls = None

            for angle in rotation_angles:
                rotated = rotate_image(img, angle)
                cls_id, conf = predict_single_image_array(rotated, model)
                if conf > best_conf:
                    best_conf = conf
                    best_cls = cls_id

            if best_cls is not None:
                class_label = CLASS_ID_TO_FOLDER.get(best_cls, str(best_cls))
                class_folder = classified_dir / class_label
                class_folder.mkdir(parents=True, exist_ok=True)

                conf_str = f"{best_conf:.3f}"
                new_filename = f"{conf_str}.jpg"
                dst_path = class_folder / new_filename
                shutil.copy2(img_path, dst_path)

                print(f" {img_path.name} → class {class_label} | saved as {new_filename}")

        except Exception as e:
            print(f" Error processing {img_path.name}: {e}")

    print(f"\n Classification complete. Results saved in: {classified_dir}")

def main():
    try:
        model_path = verify_model_path()
        print(f" Model loaded from: {model_path}")
        model = YOLO(str(model_path))
        classify_resized_images(model)
    except Exception as e:
        print(f"❌ Error in main: {e}")

if __name__ == "__main__":
    main()
