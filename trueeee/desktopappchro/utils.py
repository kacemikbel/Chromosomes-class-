import os

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

def scan_chromosome_images(base_dir):
    """
    Returns two dicts:
    - grid_images: {chromosome: [img1, img2]} for folders with exactly 2 images
    - gallery_images: list of (chromosome, img_path) for folders with >2 images
    """
    grid_images = {}
    gallery_images = []
    for chrom in sorted(os.listdir(base_dir), key=lambda x: (x.isdigit(), x)):
        chrom_dir = os.path.join(base_dir, chrom)
        if not os.path.isdir(chrom_dir):
            continue
        imgs = [os.path.join(chrom_dir, f) for f in os.listdir(chrom_dir) if f.endswith('.png')]
        if len(imgs) == 2:
            grid_images[chrom] = sorted(imgs)
        elif len(imgs) > 2:
            for img in imgs:
                gallery_images.append((chrom, img))
    return grid_images, gallery_images 