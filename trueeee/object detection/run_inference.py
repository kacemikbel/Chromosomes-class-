from ultralytics import YOLO
import os
from pathlib import Path
import pandas as pd
import cv2
import numpy as np
from datetime import datetime

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

def calculate_box_area(box):
    """Calculate area of a bounding box"""
    return (box[2] - box[0]) * (box[3] - box[1])

def filter_small_boxes(boxes, confidences, min_size=20):
    """Filter out boxes smaller than min_size in either dimension"""
    filtered_boxes = []
    filtered_confs = []
    for box, conf in zip(boxes, confidences):
        width = box[2] - box[0]
        height = box[3] - box[1]
        if width >= min_size and height >= min_size:
            filtered_boxes.append(box)
            filtered_confs.append(conf)
    return np.array(filtered_boxes), np.array(filtered_confs)

def run_inference():
    # Load the trained model
    model_path = "yolov8_chromosomes_v2/refined_training/weights/best.pt"  # Using the best trained model
    model = YOLO(model_path)
    
    # Create output directory
    output_dir = "inference_results"  # Changed to save in current directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize results list
    results_list = []
    
    # Get all images from the input directory
    input_dir = "C:/Users/safwe/Desktop/donne/yolo_labels"
    image_files = [f for f in os.listdir(input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    print(f"\nProcessing {len(image_files)} images...")
    
    for image_file in image_files:
        # Run inference
        image_path = os.path.join(input_dir, image_file)
        results = model.predict(
            source=image_path,
            conf=0.25,
            save=False,  # We'll save manually with our custom processing
            show=False,
            line_width=2,
            show_boxes=True,
        )
        
        # Process results
        for result in results:
            # Get original image
            img = cv2.imread(image_path)
            img_height, img_width = img.shape[:2]
            
            # Get boxes and confidences
            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            
            # Filter out small boxes
            boxes, confidences = filter_small_boxes(boxes, confidences, min_size=20)
            
            # Sort boxes by area (biggest to smallest)
            if len(boxes) > 0:
                areas = np.array([calculate_box_area(box) for box in boxes])
                sorted_indices = np.argsort(areas)[::-1]
                boxes = boxes[sorted_indices]
                confidences = confidences[sorted_indices]
            
            # Draw boxes on image (without confidence scores)
            for box in boxes:
                x1, y1, x2, y2 = map(int, box)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Save annotated image
            output_path = os.path.join(output_dir, f"detected_{image_file}")
            cv2.imwrite(output_path, img)
            
            # Log results
            results_list.append({
                'image': image_file,
                'detections': len(boxes),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            print(f"Image: {image_file}")
            print(f"Number of detections: {len(boxes)}")
            print(f"Saved to: {output_path}")
            print("-" * 50)
    
    # Save results to CSV
    df = pd.DataFrame(results_list)
    csv_path = os.path.join(output_dir, 'detection_results.csv')
    df.to_csv(csv_path, index=False)
    print(f"\nResults saved to CSV: {csv_path}")
    
    # Print summary
    print("\nSummary:")
    print(f"Total images processed: {len(image_files)}")
    print(f"Total detections: {df['detections'].sum()}")
    print(f"Average detections per image: {df['detections'].mean():.2f}")
    print(f"Images with no detections: {len(df[df['detections'] == 0])}")

if __name__ == "__main__":
    run_inference() 