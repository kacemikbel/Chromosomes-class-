import os
import shutil
import yaml
from pathlib import Path
from ultralytics import YOLO
import cv2
import numpy as np
from tqdm import tqdm
import torch

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def check_gpu():
    """Check if CUDA GPU is available and print device info"""
    if torch.cuda.is_available():
        device = torch.cuda.get_device_properties(0)
        print(f"\nFound GPU: {device.name}")
        print(f"Memory: {device.total_memory / 1024**3:.2f} GB")
        return True
    else:
        print("\nNo CUDA GPU found, using CPU")
        return False

def create_yolo_dataset_structure(base_dir):
    """Create YOLO dataset structure"""
    dataset_dir = Path(base_dir) / "yolo_dataset"
    dataset_dir.mkdir(exist_ok=True)
    
    # Create train, val, test directories
    for split in ['train', 'val', 'test']:
        (dataset_dir / split / 'images').mkdir(parents=True, exist_ok=True)
        (dataset_dir / split / 'labels').mkdir(parents=True, exist_ok=True)
    
    return dataset_dir

def create_label_file(image_path, class_id, output_path):
    """Create YOLO format label file"""
    try:
        # Read image to get dimensions
        img = cv2.imread(str(image_path))
        if img is None:
            print(f"Warning: Could not read image {image_path}")
            return
        
        # Create bounding box (full image)
        x_center = 0.5
        y_center = 0.5
        width = 1.0
        height = 1.0
        
        # Write label file
        with open(output_path, 'w') as f:
            f.write(f"{class_id} {x_center} {y_center} {width} {height}\n")
            
    except Exception as e:
        print(f"Error creating label for {image_path}: {str(e)}")

def prepare_dataset(input_dir, dataset_dir, split_ratio=(0.8, 0.1, 0.1)):
    """Prepare dataset for YOLO training"""
    input_dir = Path(input_dir)
    class_dirs = [d for d in input_dir.iterdir() if d.is_dir()]
    
    # Sort class directories numerically for chromosomes 1-22, then X, Y
    def sort_key(x):
        name = x.name
        if name.isdigit():
            return int(name)
        elif name == 'X':
            return 100  # Will sort after numbers 1-22
        elif name == 'Y':
            return 101  # Will sort after X
        return 102  # For any other cases
    
    class_dirs.sort(key=sort_key)
    
    print(f"Found {len(class_dirs)} classes: {[d.name for d in class_dirs]}")
    
    # Create dataset structure
    dataset_dir = create_yolo_dataset_structure(dataset_dir)
    
    # Process each class
    for class_id, class_dir in enumerate(class_dirs):
        print(f"\nProcessing class {class_id}: {class_dir.name}")
        images = list(class_dir.glob("*.*"))
        print(f"Found {len(images)} images in class {class_dir.name}")
        
        np.random.shuffle(images)
        
        # Calculate split indices
        n_train = int(len(images) * split_ratio[0])
        n_val = int(len(images) * split_ratio[1])
        
        # Split images
        train_images = images[:n_train]
        val_images = images[n_train:n_train + n_val]
        test_images = images[n_train + n_val:]
        
        # Process each split
        for split, images_split in [('train', train_images), ('val', val_images), ('test', test_images)]:
            print(f"Processing {split} split for class {class_dir.name} ({len(images_split)} images)")
            for img_path in tqdm(images_split, desc=f"{split} images"):
                if img_path.suffix.lower() in {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}:
                    # Copy image
                    dst_img = dataset_dir / split / 'images' / img_path.name
                    shutil.copy2(img_path, dst_img)
                    
                    # Create label file
                    label_path = dataset_dir / split / 'labels' / f"{img_path.stem}.txt"
                    create_label_file(img_path, class_id, label_path)

def verify_dataset(data_yaml):
    """Verify dataset structure and content"""
    try:
        # Load yaml file
        with open(data_yaml, 'r') as f:
            data = yaml.safe_load(f)
        
        base_path = Path(data['path'])
        print("\nVerifying dataset structure:")
        print(f"Base path: {base_path}")
        
        # Check directories exist
        for split in ['train', 'val', 'test']:
            images_dir = base_path / split / 'images'
            labels_dir = base_path / split / 'labels'
            
            if not images_dir.exists():
                raise ValueError(f"Missing {split}/images directory")
            if not labels_dir.exists():
                raise ValueError(f"Missing {split}/labels directory")
            
            # Count files
            image_files = list(images_dir.glob('*.*'))
            label_files = list(labels_dir.glob('*.txt'))
            
            print(f"\n{split.capitalize()} split:")
            print(f"- Images: {len(image_files)}")
            print(f"- Labels: {len(label_files)}")
            
            if len(image_files) == 0:
                raise ValueError(f"No images found in {split}/images")
            if len(label_files) == 0:
                raise ValueError(f"No labels found in {split}/labels")
            
            # Verify matching files
            image_stems = {f.stem for f in image_files}
            label_stems = {f.stem for f in label_files}
            
            missing_labels = image_stems - label_stems
            if missing_labels:
                print(f"Warning: {len(missing_labels)} images missing labels in {split}")
                print(f"First few missing: {list(missing_labels)[:5]}")
            
            # Check label format
            for label_file in label_files[:5]:  # Check first 5 labels
                with open(label_file, 'r') as f:
                    lines = f.readlines()
                    if not lines:
                        print(f"Warning: Empty label file {label_file}")
                    for line in lines:
                        parts = line.strip().split()
                        if len(parts) != 5:
                            raise ValueError(f"Invalid label format in {label_file}")
                        class_id = int(parts[0])
                        if class_id >= len(data['names']):
                            raise ValueError(f"Invalid class ID {class_id} in {label_file}")
        
        print("\nDataset verification completed successfully!")
        return True
        
    except Exception as e:
        print(f"\nDataset verification failed: {str(e)}")
        return False

def train_yolo_model(data_yaml, epochs=100, imgsz=640, batch=16, patience=50):
    """Train YOLOv8 model with early stopping"""
    try:
        # Verify dataset first
        if not verify_dataset(data_yaml):
            raise ValueError("Dataset verification failed")
        
        # Check GPU availability
        has_gpu = check_gpu()
        device = 0 if has_gpu else 'cpu'
        
        # Load a model
        print("\nInitializing YOLOv8 model...")
        model = YOLO('yolov8n.pt')
        
        print("\nStarting training with parameters:")
        print(f"- Epochs: {epochs}")
        print(f"- Image size: {imgsz}")
        print(f"- Batch size: {batch}")
        print(f"- Early stopping patience: {patience}")
        print(f"- Device: {'GPU' if has_gpu else 'CPU'}")
        
        # Train the model with early stopping
        results = model.train(
            data=data_yaml,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            patience=patience,
            save=True,
            save_period=1,
            device=device,
            verbose=True,
            pretrained=True,
            optimizer='SGD',
            lr0=0.01,
            lrf=0.01,
            momentum=0.937,
            weight_decay=0.0005,
            warmup_epochs=3.0,
            warmup_momentum=0.8,
            warmup_bias_lr=0.1,
            box=7.5,
            cls=0.5,
            dfl=1.5,
            pose=12.0,
            kobj=1.0,
            label_smoothing=0.0,
            nbs=64,
            overlap_mask=True,
            mask_ratio=4,
            dropout=0.0,
            val=True,
            plots=True
        )
        
        print("\nTraining completed successfully!")
        return results
        
    except Exception as e:
        print(f"\nTraining failed: {str(e)}")
        return None

if __name__ == "__main__":
    # Set paths
    work_dir = Path("work on")
    base_dir = Path(".")
    
    # Prepare dataset
    print("\nPreparing dataset...")
    prepare_dataset(work_dir, base_dir)
    
    # Train model
    print("\nStarting model training...")
    data_yaml = "yolo_dataset/dataset.yaml"
    train_yolo_model(data_yaml) 