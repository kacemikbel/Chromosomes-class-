import os
from pathlib import Path

# Project root directory - the JFK directory
PROJECT_ROOT = Path(__file__).parent.absolute()

# Base directories
TRUEEEE_DIR = PROJECT_ROOT / "trueeee"
TRANSPARENT_DIR = PROJECT_ROOT / "transparent"
HACKJOY_DIR = PROJECT_ROOT / "HackJoy"
FEATURE_EXTRACT_DIR = PROJECT_ROOT / "featureextract"
RANDOM_FOREST_DIR = PROJECT_ROOT / "randomForestForValidation"
DESKTOP_APP_DIR = PROJECT_ROOT / "desktopappchro"
DOCUMENTATION_DIR = PROJECT_ROOT / "Documentation"

# Data directories within trueeee
DETECTED_DIR = TRUEEEE_DIR / "detected"
MATCHED_PAIRS_DIR = TRUEEEE_DIR / "matched_pairs"
LABELED_CROPS_DIR = TRUEEEE_DIR / "labeled_crops"
ENHANCED_DIR = TRUEEEE_DIR / "enhanced"
RUNS_DIR = TRUEEEE_DIR / "runs"
YOLO_DATASET_DIR = TRUEEEE_DIR / "yolo_dataset"
SINGLE_CHROM_DATASET_DIR = TRUEEEE_DIR / "single_chrom_yolo_dataset_plus_train"
METAPHASE_DATASET_DIR = TRUEEEE_DIR / "metpahase_yolo_dataset"

# Model files
BEST_MODEL_PTH = TRUEEEE_DIR / "best_model.pth"
BEST_PT = TRUEEEE_DIR / "best.pt"
YOLO11N_PT = TRUEEEE_DIR / "yolo11n.pt"
YOLOV8N_PT = TRUEEEE_DIR / "yolov8n.pt"

# SAM model paths
SAM_CHECKPOINT = HACKJOY_DIR / "segment_anything" / "sam_vit_h_4b8939.pth"

# Specific detection subdirectories
SEGMENTS_DIR = DETECTED_DIR / "segments"
SEGMENTS_PADDED_DIR = DETECTED_DIR / "segments_padded"
CLASSIFIED_DIR = DETECTED_DIR / "classified"
CLEAN_DIR = DETECTED_DIR / "clean"
RESIZED_DIR = DETECTED_DIR / "resized"
RESULTS_DIR = DETECTED_DIR / "results"
CROPS_DIR = RESULTS_DIR / "crops"
ALL_PREDICTIONS_DIR = RESULTS_DIR / "all_predictions"
RESIZED_SEGMENTS_DIR = RESULTS_DIR / "resized_segments"
CONTRAST_ENHANCED_SEGMENTS_DIR = RESULTS_DIR / "contrast_enhanced_segments"

# Transparent processing directories
VERTICALISED_AFTER_DETECTION_DIR = TRANSPARENT_DIR / "verticalised after detection"
SAM_MASKS_DIR = TRANSPARENT_DIR / "sam_masks"
TRANSPARENT_CHROMOSOMES_DIR = TRANSPARENT_DIR / "transparent_chromosomes"

# HackJoy directories
CHROMOSOME_CROPS_192_CLEAN_DIR = HACKJOY_DIR / "chromosome_crops_192_clean"
SEGMENT_ANYTHING_DIR = HACKJOY_DIR / "segment_anything"

# Feature extraction directories
AUGMENTED_DIR = FEATURE_EXTRACT_DIR / "augmented"
READY_TO_DISPLAY_DIR = FEATURE_EXTRACT_DIR / "ready_to_display"

# Random forest model path
CHROMOSOME_RANDOM_FOREST_PKL = RANDOM_FOREST_DIR / "chromosome_random_forest.pkl"

# Desktop app directories
DESKTOP_RESULTS_DIR = DESKTOP_APP_DIR / "results"
DESKTOP_TRANSPARENT_CHROMOSOMES_DIR = DESKTOP_APP_DIR / "transparent_chromosomes"

# Image enhancement parameters
CONTRAST_FACTOR = 1.5  # Factor for contrast enhancement
ENHANCED_FOLDER = "enhanced"  # Name of the folder to save enhanced images

# Training model paths
YOLOV8_CHROMOSOMES_WEIGHTS = TRUEEEE_DIR / "object detection" / "yolov8_chromosomes_v2" / "refined_training" / "weights" / "best.pt"
TRAIN3_WEIGHTS = RUNS_DIR / "detect" / "train3" / "weights" / "best.pt"

# Dataset configuration paths
DATA_YAML = TRUEEEE_DIR / "data.yaml"

# Ensure all directories exist
def create_directories():
    """Create all necessary directories if they don't exist."""
    directories = [
        DETECTED_DIR, SEGMENTS_DIR, SEGMENTS_PADDED_DIR, CLASSIFIED_DIR, CLEAN_DIR,
        RESIZED_DIR, RESULTS_DIR, CROPS_DIR, ALL_PREDICTIONS_DIR, 
        RESIZED_SEGMENTS_DIR, CONTRAST_ENHANCED_SEGMENTS_DIR,
        VERTICALISED_AFTER_DETECTION_DIR, SAM_MASKS_DIR, TRANSPARENT_CHROMOSOMES_DIR,
        CHROMOSOME_CROPS_192_CLEAN_DIR, AUGMENTED_DIR, READY_TO_DISPLAY_DIR,
        DESKTOP_RESULTS_DIR, DESKTOP_TRANSPARENT_CHROMOSOMES_DIR
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    create_directories()
    print("All directories created successfully!") 