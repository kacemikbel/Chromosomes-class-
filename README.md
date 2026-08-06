# Chromosome Analyzer

A comprehensive desktop application for automated chromosome detection, classification, and karyotyping from metaphase images. This system combines deep learning models (YOLOv8, SAM) with machine learning validation (Random Forest) to provide accurate chromosome analysis for clinical diagnosis.

## 🔬 Overview

The Chromosome Analyzer is a production-ready clinical tool that automates the traditionally manual process of karyotyping. It detects individual chromosomes from metaphase images, classifies them into groups (1-22, X, Y), validates the results, and generates standard or Denver system karyograms.

### Key Features

- **Automated Detection**: YOLOv8-based chromosome detection with SAM segmentation refinement
- **Multi-Angle Classification**: Rotational voting system (0°, 90°, 180°, 270°) for accurate classification
- **AI Validation**: Random Forest model validates classifications and detects anomalies
- **Interactive Karyogram Builder**: Drag-and-drop interface for standard and Denver system karyograms
- **Chromosome Inspector**: Manual adjustment tools for rotation, scale, mirroring, and quality control
- **User Management**: Secure login system with password policies and user roles
- **Anomaly Detection**: Identifies numerical chromosomal abnormalities (Turner, Klinefelter, etc.)

## 🏗️ Architecture

### Processing Pipeline

```
Image Upload → Detection (YOLOv8) → Segmentation (SAM) → Verticalization (PCA) 
→ Classification (Multi-angle voting) → Validation (Random Forest) 
→ Karyogram Generation → Export
```

### Core Components

- **Detection Module**: `desktopappchro/detect_chromosomes_app.py`
- **Classification Module**: `desktopappchro/classify_chromosomes.py`
- **Validation Module**: `featureextract/chromosome_validator.py`
- **GUI Framework**: PyQt5-based desktop application
- **Main Entry Point**: `desktopappchro/login.py`

## 📋 Requirements

### System Requirements

- **OS**: Windows 10/11 (primary), Linux (Docker support)
- **Python**: 3.7 - 3.10
- **RAM**: Minimum 2GB, recommended 4GB+
- **GPU**: Optional (CUDA-capable for acceleration)
- **Storage**: ~5GB for models and dependencies

### Python Dependencies

Core dependencies (see `desktopappchro/requirements.txt`):
```
PyQt5==5.15.9
numpy>=1.21.0
Pillow>=9.0.0
scikit-learn>=1.0.0
joblib>=1.1.0
```

Extended dependencies (see `ChromosomeAnalyzer_Portable/requirements.txt`):
```
opencv-python==4.8.1.78
pandas==2.0.3
matplotlib==3.7.2
scipy==1.11.1
scikit-image==0.21.0
torch (for deep learning models)
ultralytics (YOLOv8 framework)
segment-anything (SAM segmentation)
```

## 🚀 Installation & Setup

### Option 1: Standard Installation (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd <project-directory>
```

2. **Create a virtual environment**
```bash
python -m venv venv
```

3. **Activate the virtual environment**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. **Install dependencies**
```bash
# Install core dependencies
pip install -r desktopappchro/requirements.txt

# Install extended dependencies (for full functionality)
pip install -r ChromosomeAnalyzer_Portable/requirements.txt
```

5. **Download required models**

Ensure the following model files are in place:
- `trueeee/best.pt` - YOLOv8 classifier model
- `trueeee/yolov8n.pt` - YOLOv8 detection model
- `randomForestForValidation/chromosome_random_forest.pkl` - Random Forest validator
- `HackJoy/segment_anything/sam_vit_h_4b8939.pth` - SAM segmentation model

### Option 2: Docker Installation

1. **Build the Docker image**
```bash
docker-compose build
```

2. **Run the application**
```bash
# Linux/Mac (X11 forwarding)
xhost +local:docker
docker-compose up

# Windows (requires X server like VcXsrv)
# Configure X server first, then:
docker-compose up
```

### Option 3: Portable Executable (Windows)

Use PyInstaller to create a standalone executable:

```bash
# Build ultimate executable with all dependencies
python create_ultimate_exe.py

# Or use one of the spec files
pyinstaller ChromosomeAnalyzer_Ultimate.spec
```

The executable will be in the `dist/` folder.

## 🎯 How to Run

### Running the Application

1. **Navigate to the application directory**
```bash
cd desktopappchro
```

2. **Launch the application**
```bash
python login.py
```

3. **Default Login Credentials**

Check `desktopappchro/users.txt` for existing users or create a new user through the settings panel.

### First-Time Setup

1. Launch the application
2. Click the settings icon (gear icon, top-left)
3. Create a new user with a secure password
4. Password requirements:
   - Minimum 8 characters
   - Uppercase and lowercase letters
   - Numbers
   - Special characters

## 📖 Usage Workflow

### 1. Login
- Enter username and password
- Access settings for user management and password changes

### 2. Upload Image
- Click "Upload Image" button
- Select a metaphase image (.png, .jpg, .bmp)
- View preview in the center panel

### 3. Detect Chromosomes
- Click "Detect" button
- YOLOv8 detects chromosomes and draws bounding boxes
- SAM refines segmentation
- View detection results with chromosome count

### 4. Manual Detection (Optional)
- Click "Add Bounding Box" for manual refinement
- Draw boxes around missed chromosomes
- Save manual selections

### 5. Classify Chromosomes
- Click "Classify" button
- System processes each chromosome:
  - Rotates through multiple angles
  - Classifies at each angle
  - Uses voting for final classification
- View classified chromosomes in gallery

### 6. Validate Results
- Click "Validate" button
- Random Forest model checks classifications
- System verifies:
  - Total count (should be 46 for normal karyotype)
  - Sex chromosome configuration
  - Numerical anomalies
- Review and confirm suggested corrections

### 7. Generate Karyogram
- Choose karyogram type:
  - **Standard Karyogram**: Free-form arrangement
  - **Denver System**: Organized by groups (A-G)
- Interactive manipulation:
  - Drag and drop chromosomes
  - Rotate, scale, mirror
  - Adjust positioning
- Export as PNG

### 8. Chromosome Inspector
- Click on individual chromosomes for detailed analysis
- Adjust rotation, scale, and orientation
- View banding patterns
- Override classification if needed

## 📁 Project Structure

```
.
├── desktopappchro/              # Main GUI application
│   ├── login.py                 # Entry point
│   ├── main_window.py           # Main application window
│   ├── detect_chromosomes_app.py # Detection module
│   ├── classify_chromosomes.py  # Classification module
│   ├── karyogram_widget.py      # Karyogram builder
│   ├── chromosome_inspector.py  # Inspector tool
│   └── users.txt                # User credentials
├── trueeee/                     # Model weights and datasets
│   ├── best.pt                  # YOLOv8 classifier
│   ├── yolov8n.pt              # YOLOv8 detector
│   └── detected/               # Detection results
├── featureextract/              # Feature extraction and validation
│   ├── chromosome_validator.py  # Random Forest validator
│   └── feature_extractor.py    # Feature extraction
├── randomForestForValidation/   # Random Forest model
│   └── chromosome_random_forest.pkl
├── transparent/                 # Segmentation and transparency
│   ├── sam_masks/              # SAM segmentation masks
│   └── transparent_chromosomes/ # Transparent images
├── HackJoy/                     # SAM model directory
│   └── segment_anything/
│       └── sam_vit_h_4b8939.pth
├── Documentation/               # System documentation
│   ├── system.txt              # System overview
│   ├── technical.txt           # Technical details
│   └── workflow.txt            # Workflow documentation
├── config.py                    # Centralized path configuration
├── Dockerfile                   # Docker configuration
├── docker-compose.yml          # Docker Compose setup
└── README.md                   # This file
```

## 🔧 Configuration

### Path Configuration

All paths are centralized in `config.py`. Key directories:

- `PROJECT_ROOT`: Base project directory
- `TRUEEEE_DIR`: Model weights and datasets
- `TRANSPARENT_DIR`: Segmentation masks
- `FEATURE_EXTRACT_DIR`: Feature extraction
- `DESKTOP_APP_DIR`: GUI application
- `RANDOM_FOREST_DIR`: Validation models

### Model Paths

- Detection model: `trueeee/yolov8n.pt`
- Classification model: `trueeee/best.pt`
- Validation model: `randomForestForValidation/chromosome_random_forest.pkl`
- SAM model: `HackJoy/segment_anything/sam_vit_h_4b8939.pth`

## 🧪 Testing

### Running Tests

```bash
# Navigate to test directory
cd desktopappchro

# Run detection test
python run_detection.py

# Run classification test
python classify_chromosomes.py

# Run validation test
cd ../featureextract
python chromosome_validator.py
