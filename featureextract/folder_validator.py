from pathlib import Path
import os

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def validate_folder_structure(input_dir):
    """
    Validates the chromosome folder structure and returns validation results.
    """
    input_path = Path(input_dir)
    results = {
        'missing_chromosomes': [],
        'sex_chromosomes': {
            'X': {'exists': False, 'image_count': 0},
            'Y': {'exists': False, 'image_count': 0}
        },
        'validation_status': 'valid'
    }
    
    # Check for chromosomes 1-22
    for chrom in range(1, 23):
        chrom_dir = input_path / str(chrom)
        if not chrom_dir.exists():
            results['missing_chromosomes'].append(str(chrom))
            results['validation_status'] = 'invalid'
        else:
            # Count images in the folder
            image_count = len([f for f in chrom_dir.glob('*_transparent.png')])
            if image_count != 2:
                results['validation_status'] = 'invalid'
    
    # Check sex chromosomes
    x_dir = input_path / 'X'
    y_dir = input_path / 'Y'
    
    if x_dir.exists():
        results['sex_chromosomes']['X']['exists'] = True
        results['sex_chromosomes']['X']['image_count'] = len([f for f in x_dir.glob('*_transparent.png')])
    
    if y_dir.exists():
        results['sex_chromosomes']['Y']['exists'] = True
        results['sex_chromosomes']['Y']['image_count'] = len([f for f in y_dir.glob('*_transparent.png')])
    
    # Validate sex chromosome configuration
    x_count = results['sex_chromosomes']['X']['image_count']
    y_count = results['sex_chromosomes']['Y']['image_count']
    
    if not (x_count == 2 or (x_count == 1 and y_count == 1)):
        results['validation_status'] = 'invalid'
    
    return results 