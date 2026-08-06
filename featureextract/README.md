# Chromosome Image Validation System

This system validates and reclassifies chromosome images using a trained Random Forest model. It performs the following tasks:

1. Validates folder structure and chromosome counts
2. Counts total images and checks for healthy karyotype (46 chromosomes)
3. Reclassifies images using the trained model
4. Generates comprehensive validation reports

## Requirements

- Python 3.7+
- Required packages (install using `pip install -r requirements.txt`):
  - numpy
  - opencv-python
  - pandas
  - scikit-learn

## Directory Structure

The input directory should contain subfolders for each chromosome (1-22, X, and optionally Y). Each subfolder should contain two images per chromosome in the format:
- `{chromosome}a_transparent.png`
- `{chromosome}b_transparent.png`

Example:
```
ready_to_display/
├── 1/
│   ├── 1a_transparent.png
│   └── 1b_transparent.png
├── 2/
│   ├── 2a_transparent.png
│   └── 2b_transparent.png
...
├── X/
│   ├── Xa_transparent.png
│   └── Xb_transparent.png
└── Y/
    └── Ya_transparent.png
```

## Usage

1. Install the required packages:
```bash
pip install -r requirements.txt
```

2. Run the validation script:
```bash
python chromosome_validator.py
```

The script will:
- Validate the folder structure
- Count images in each chromosome folder
- Check for healthy karyotype (46 chromosomes)
- Reclassify images using the trained model
- Generate reports in the `validation_reports` directory

## Output

The system generates three types of reports:
1. `validation_report_{timestamp}.json`: Complete validation results
2. `classification_results_{timestamp}.csv`: Detailed classification results for each image
3. `validation_summary_{timestamp}.json`: Summary of validation findings

## Notes

- The system expects a trained Random Forest model at the specified path
- Images should be in PNG format with transparent backgrounds
- The system will flag any missing chromosomes or misclassified images
- Reports are generated with timestamps to track different validation runs 