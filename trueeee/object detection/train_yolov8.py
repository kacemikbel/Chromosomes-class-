from ultralytics import YOLO
import os
from pathlib import Path

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

def train_model():
    # Initialize YOLO model
    model = YOLO('yolov8n.pt')  # Load a pretrained model

    # Training configuration
    config = {
        'data': 'dataset.yaml',
        'imgsz': 1024,
        'batch': 8,
        'epochs': 100,
        'patience': 20,
        'project': 'yolov8_chromosomes_v2',
        'name': 'refined_training',
        'device': 0,
        'workers': 4,
        'optimizer': 'auto',
        'lr0': 0.001,
        'lrf': 0.01,
        'momentum': 0.937,
        'weight_decay': 0.0005,
        'warmup_epochs': 3,
        'warmup_momentum': 0.8,
        'warmup_bias_lr': 0.1,
        'box': 7.5,
        'cls': 0.5,
        'dfl': 1.5,
        'hsv_h': 0.015,
        'hsv_s': 0.7,
        'hsv_v': 0.4,
        'degrees': 0.0,
        'translate': 0.1,
        'scale': 0.5,
        'shear': 0.0,
        'perspective': 0.0,
        'flipud': 0.0,
        'fliplr': 0.5,
        'mosaic': 1.0,
        'mixup': 0.0,
        'copy_paste': 0.3,
        'exist_ok': True,
        'verbose': True,
        'single_cls': True,
    }

    # Train the model
    results = model.train(**config)
    
    # Print training results
    print("\nTraining completed!")
    print(f"Best model saved at: {results.best}")
    print(f"Training metrics: {results.metrics}")
    
    return model, results

def run_inference(model, source_dir):
    print("\nRunning inference on validation set...")
    results = model.predict(
        source=source_dir,
        conf=0.25,
        save=True,
        save_txt=True,
        save_conf=True,
        show=False,
        show_labels=True,
        show_conf=True,
        line_width=2,
        boxes=True,
        augment=True,
    )
    
    # Print detection statistics
    total_detections = 0
    for result in results:
        num_detections = len(result.boxes)
        total_detections += num_detections
        print(f"Image: {Path(result.path).name}, Detections: {num_detections}")
    
    print(f"\nTotal detections across all images: {total_detections}")
    print(f"Average detections per image: {total_detections/len(results):.2f}")

if __name__ == "__main__":
    # Train the model
    model, results = train_model()
    
    # Run inference on validation set
    validation_dir = r"C:\Users\safwe\Desktop\donne\yolo_labels"
    run_inference(model, validation_dir) 