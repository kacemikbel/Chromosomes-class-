import os
import json
import cv2
import numpy as np

# 📁 Dossier source contenant les .json et .jpg
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

base_dir = r"C:\Users\safwe\Desktop\ya rabi\karplusjson"

# 📁 Dossier de sortie pour les crops classés
output_dir = r"C:\Users\safwe\Desktop\ya rabi\labeled_crops"
os.makedirs(output_dir, exist_ok=True)

# 🔁 Parcourir les fichiers JSON
for file in os.listdir(base_dir):
    if file.endswith(".json"):
        json_path = os.path.join(base_dir, file)

        with open(json_path, 'r') as f:
            data = json.load(f)

        image_name = file.replace(".json", ".jpg")
        image_path = os.path.join(base_dir, image_name)

        if not os.path.exists(image_path):
            print(f"❌ Image not found for {image_name}")
            continue

        image = cv2.imread(image_path)
        if image is None:
            print(f"❌ Failed to load image: {image_path}")
            continue

        h, w = image.shape[:2]

        for i, shape in enumerate(data['shapes']):
            label = shape['label']
            points = shape['points']
            shape_type = shape.get('shape_type', 'rectangle')

            crop = None

            # Rectangle crop
            if shape_type == 'rectangle':
                (x1, y1), (x2, y2) = points
                x1, y1 = int(min(x1, x2)), int(min(y1, y2))
                x2, y2 = int(max(x1, x2)), int(max(y1, y2))
                crop = image[y1:y2, x1:x2]

            # Polygon crop
            elif shape_type == 'polygon':
                mask = np.zeros((h, w), dtype=np.uint8)
                pts = np.array(points, np.int32).reshape((-1, 1, 2))
                cv2.fillPoly(mask, [pts], 255)
                masked = cv2.bitwise_and(image, image, mask=mask)
                x, y, w_box, h_box = cv2.boundingRect(pts)
                crop = masked[y:y+h_box, x:x+w_box]

            # Skip if crop is invalid
            if crop is None or crop.size == 0:
                print(f"⚠️ Skipping empty crop from {file}, label={label}")
                continue

            # Créer le dossier de classe
            class_dir = os.path.join(output_dir, label)
            os.makedirs(class_dir, exist_ok=True)

            # Sauvegarder l'image croppée
            save_path = os.path.join(class_dir, f"{os.path.splitext(image_name)[0]}_chr{i}.jpg")
            cv2.imwrite(save_path, crop)

print("✅ Segmentation terminée et sauvegardée par classe dans 'labeled_crops'")
