from ultralytics import YOLO
import cv2
import os
import shutil
from pathlib import Path
from tqdm import tqdm
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# Helper to extract class from filename (assumes format like '1_001.jpg')
def get_class_from_filename(filename):
    return filename.split('_')[0]

def predict_chromosomes(model_path, input_dir, output_dir):
    """
    Use trained YOLOv8 model to predict on enhanced chromosome images
    """
    # Load the model
    print(f"\nLoading model from {model_path}")
    model = YOLO(model_path)
    
    # Create output directory and subfolders
    output_dir = Path(output_dir)
    images_dir = output_dir / "images"
    labels_dir = output_dir / "labels"
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    
    # Get all enhanced images
    input_dir = Path(input_dir)
    image_files = list(input_dir.glob("*.jpg")) 
    
    if not image_files:
        print(f"No JPG files found in {input_dir}")
        return
    
    print(f"\nProcessing {len(image_files)} chromosome images...")
    
    # Group images by class
    class_to_images = {}
    for img_path in input_dir.glob('*.jpg'):
        cls = get_class_from_filename(img_path.name)
        class_to_images.setdefault(cls, []).append(img_path)

    for cls, img_paths in class_to_images.items():
        predictions = []
        for img_path in img_paths:
            results = model(img_path)
            # Get the highest confidence score for this image
            max_conf = 0.0
            for r in results:
                if hasattr(r, 'boxes') and r.boxes is not None and len(r.boxes) > 0:
                    confs = r.boxes.conf.cpu().numpy()
                    if len(confs) > 0:
                        max_conf = max(max_conf, confs.max())
            predictions.append((img_path, max_conf, results))
        # Sort by confidence, keep top 3
        predictions.sort(key=lambda x: x[1], reverse=True)
        top_predictions = predictions
        for img_path, conf, results in top_predictions:
            # Save prediction image
            save_path = images_dir / img_path.name
            for r in results:
                if hasattr(r, 'plot'):
                    im_array = r.plot()
                    cv2.imwrite(str(save_path), im_array)
            # Save label file
            label_path = labels_dir / f"{img_path.stem}.txt"
            for r in results:
                if hasattr(r, 'boxes') and r.boxes is not None and len(r.boxes) > 0:
                    with open(label_path, 'w') as f:
                        for box in r.boxes:
                            cls_id = int(box.cls.cpu().numpy()[0])
                            conf = float(box.conf.cpu().numpy()[0])
                            xywh = box.xywh.cpu().numpy()[0]
                            f.write(f"{cls_id} {xywh[0]:.6f} {xywh[1]:.6f} {xywh[2]:.6f} {xywh[3]:.6f} {conf:.4f}\n")
    
    print(f"\n✅ All predictions saved to: {output_dir}\n  - Images: {images_dir}\n  - Labels: {labels_dir}")

if __name__ == "__main__":
    # Model path (best model from training)
    model_path = str(config.TRAIN3_WEIGHTS)
    
    # Input directory with resized images
    input_dir = str(config.CROPS_DIR / "resized")
    
    # Output directory for predictions
    output_dir = str(config.ALL_PREDICTIONS_DIR)
    
    # Run predictions
    predict_chromosomes(model_path, input_dir, output_dir) 