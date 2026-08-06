import cv2
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from skimage.morphology import medial_axis, skeletonize
from pathlib import Path
from preprocess import preprocess_image

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def calculate_compactness(mask):
    # mask: binary mask, True for chromosome, False for background
    mask_uint8 = (mask * 255).astype(np.uint8)
    contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)
    perimeter = cv2.arcLength(largest, True)
    if perimeter == 0:
        return 0.0
    compactness = (4 * np.pi * area) / (perimeter * perimeter)
    return compactness

def process_image(image_path):
    # Robust preprocessing and mask cleaning
    original, cleaned_mask = preprocess_image(str(image_path))
    mask = cleaned_mask > 0

    # Medial axis extraction
    medial_axis_img, distance = medial_axis(mask, return_distance=True)
    coords = np.column_stack(np.where(medial_axis_img))
    width_profile = [2 * distance[r, c] for r, c in coords]
    medial_axis_length = np.count_nonzero(medial_axis_img)
    area = np.count_nonzero(mask)
    mean_width = float(np.mean(width_profile)) if width_profile else 0
    min_width = float(np.min(width_profile)) if width_profile else 0
    max_width = float(np.max(width_profile)) if width_profile else 0
    compactness = calculate_compactness(mask)

    # Skeleton extraction and length
    skeleton = skeletonize(mask)
    skeleton_length = np.count_nonzero(skeleton)

    # Set the style
    sns.set_style("whitegrid")
    sns.set_context("notebook", font_scale=1.2)

    # Create organized 3x2 grid visualization
    fig = plt.figure(figsize=(12, 14))
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.2])

    # Row 1
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.imshow(original, cmap='gray')
    ax1.set_title('Original Image', fontsize=12, pad=10)
    ax1.axis('off')

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.imshow(cleaned_mask, cmap='gray')
    ax2.set_title('Cleaned Mask', fontsize=12, pad=10)
    ax2.axis('off')

    # Row 2
    ax3 = fig.add_subplot(gs[1, 0])
    rgb_mask = np.stack([cleaned_mask]*3, axis=-1)
    rgb_mask = rgb_mask.copy()
    for y, x in coords:
        rgb_mask[y, x] = [0, 255, 0]  # Green medial axis
    ax3.imshow(rgb_mask)
    ax3.set_title('Medial Axis Overlay', fontsize=12, pad=10)
    ax3.axis('off')

    ax4 = fig.add_subplot(gs[1, 1])
    ax4.imshow(cleaned_mask, cmap='gray')
    if len(coords) > 0:
        coords_arr = np.array(coords)
        ax4.scatter(coords_arr[:,1], coords_arr[:,0], c=width_profile, cmap='cool', s=8, label='Width')
        cbar = plt.colorbar(ax4.collections[0], ax=ax4, fraction=0.046, pad=0.04)
        cbar.set_label('Local Width (px)')
    ax4.set_title('Width Profile (Medial Axis)', fontsize=12, pad=10)
    ax4.axis('off')

    # Row 3
    ax5 = fig.add_subplot(gs[2, 0])
    if len(coords) > 0:
        coords_arr = np.array(coords)
        order = np.argsort(coords_arr[:, 0])
        sorted_widths = np.array(width_profile)[order]
        norm_pos = np.linspace(0, 1, len(sorted_widths))
        ax5.plot(norm_pos, sorted_widths, color='purple')
        ax5.set_xlabel('Normalized Position Along Medial Axis')
        ax5.set_ylabel('Width (px)')
        ax5.set_title('Width vs. Position Along Chromosome')
        ax5.grid(True)
    else:
        ax5.set_visible(False)

    ax6 = fig.add_subplot(gs[2, 1])
    ax6.axis('off')
    feature_text = (
        f'Feature Analysis Report\n\n'
        f'1. Area: {area} pixels\n'
        f'2. Skeleton Length: {skeleton_length} pixels\n'
        f'3. Medial Axis Length: {medial_axis_length} pixels\n'
        f'4. Mean Width: {mean_width:.2f} px\n'
        f'   Min Width: {min_width:.2f} px\n'
        f'   Max Width: {max_width:.2f} px\n'
        f'5. Compactness: {compactness:.4f}\n'
        f'\nNote: All measurements are in pixels.'
    )
    ax6.text(0.05, 0.5, feature_text, fontsize=11, va='center', 
             bbox=dict(facecolor='white', alpha=0.8, edgecolor='gray', boxstyle='round,pad=1'))

    plt.suptitle('Chromosome Medial Axis & Width Profile Analysis', fontsize=16, y=0.98)
    plt.tight_layout(pad=2.0)

    # Save results
    output_dir = Path('results')
    output_dir.mkdir(exist_ok=True)
    plt.savefig(output_dir / 'medial_axis_width_analysis.png', dpi=300, bbox_inches='tight')

    # Print results
    print("\nFeature Extraction Results:")
    print(f"Area: {area}")
    print(f"Skeleton Length: {skeleton_length}")
    print(f"Medial Axis Length: {medial_axis_length}")
    print(f"Mean Width: {mean_width:.2f} px (min: {min_width:.2f}, max: {max_width:.2f})")
    print(f"Compactness: {compactness:.4f}")
    print(f"\nResults saved to {output_dir}")

    # Always show the plot
    plt.show()

if __name__ == "__main__":
    image_path = Path("image2.png")
    process_image(image_path) 