from pathlib import Path
import re

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def count_images(input_dir):
    """
    Counts the total number of images and images per chromosome, regardless of folder structure or filename pattern.
    Chromosome is inferred from the start of the filename (e.g., 1a.png -> '1', Xa.png -> 'X').
    """
    input_path = Path(input_dir)
    results = {
        'total': 0,
        'per_chromosome': {},
        'is_healthy': False
    }
    image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tif'}
    # Recursively find all image files
    all_images = list(input_path.rglob('*'))
    for img_path in all_images:
        if img_path.is_file() and img_path.suffix.lower() in image_extensions:
            # Infer chromosome from filename: starts with 1-22, X, or Y
            match = re.match(r'^(\d+|X|Y)', img_path.stem, re.IGNORECASE)
            if match:
                chrom = match.group(1).upper()
                results['per_chromosome'][chrom] = results['per_chromosome'].get(chrom, 0) + 1
                results['total'] += 1
    # Check if the karyotype is healthy (46 chromosomes)
    results['is_healthy'] = results['total'] == 46
    return results 