import matplotlib
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from feature_extractor import extract_features


def create_visualization_dashboard(validation_results, input_dir):
    """
    Creates a comprehensive visualization dashboard of the validation results.
    """
    input_path = Path(input_dir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create reports directory
    reports_dir = input_path.parent / "validation_reports"
    reports_dir.mkdir(exist_ok=True)
    
    # Set the style
    plt.style.use('ggplot')
    sns.set_theme()
    
    # Create figure with subplots
    fig = plt.figure(figsize=(22, 16))
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1.2, 0.7])
    
    # 1. Chromosome Distribution Plot
    ax1 = fig.add_subplot(gs[0, 0])
    chromosome_counts = validation_results['image_count']['per_chromosome']
    # Sort chromosomes numerically, X/Y at end
    chroms = [c for c in chromosome_counts.keys() if c.isdigit()]
    chroms = sorted(chroms, key=lambda x: int(x))
    if 'X' in chromosome_counts: chroms.append('X')
    if 'Y' in chromosome_counts: chroms.append('Y')
    counts = [chromosome_counts[c] for c in chroms]
    bars = ax1.bar(chroms, counts, color='#4682B4')
    ax1.set_title('Chromosome Distribution', fontsize=16, pad=12)
    ax1.set_xlabel('Chromosome', fontsize=14)
    ax1.set_ylabel('Number of Images', fontsize=14)
    ax1.tick_params(axis='x', rotation=0, labelsize=12)
    ax1.tick_params(axis='y', labelsize=12)
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax1.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width() / 2, height),
                     xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=12)
    # Add expected count line
    ax1.axhline(y=2, color='r', linestyle='--', alpha=0.5, label='Expected Count')
    ax1.legend(fontsize=12)
    ax1.grid(True, axis='y', linestyle=':', alpha=0.6)
    
    # 2. Misclassification Pattern
    ax2 = fig.add_subplot(gs[0, 1])
    misclassified = [r for r in validation_results['reclassification'] if not r['is_correct']]
    if misclassified:
        df_misclassified = pd.DataFrame(misclassified)
        confusion_matrix = pd.crosstab(
            df_misclassified['current_label'],
            df_misclassified['predicted_label']
        )
        # Only show labels that actually appear
        confusion_matrix = confusion_matrix.loc[(confusion_matrix != 0).any(axis=1), (confusion_matrix != 0).any(axis=0)]
        sns.heatmap(confusion_matrix, annot=True, fmt='d', cmap='magma', ax=ax2, cbar_kws={'label': 'Count'})
        ax2.set_title('Misclassification Pattern', fontsize=16, pad=12)
        ax2.set_xlabel('Predicted Label', fontsize=14)
        ax2.set_ylabel('Current Label', fontsize=14)
        ax2.tick_params(axis='x', rotation=45, labelsize=12)
        ax2.tick_params(axis='y', labelsize=12)
    else:
        ax2.text(0.5, 0.5, 'No Misclassifications Found', 
                horizontalalignment='center', verticalalignment='center',
                transform=ax2.transAxes, fontsize=14)
        ax2.set_title('Misclassification Pattern', fontsize=16, pad=12)
        ax2.axis('off')
    
    # 3. Feature Distribution for Correct vs Incorrect
    ax3 = fig.add_subplot(gs[1, :])
    all_features = []
    all_labels = []
    for result in validation_results['reclassification']:
        features = extract_features(result['image_path'])
        all_features.append(features)
        all_labels.append('Correct' if result['is_correct'] else 'Incorrect')
    df_features = pd.DataFrame(all_features, columns=[
        'Area', 'SkeletonLength', 'MedialAxis', 'MeanWidth', 'MaxWidth', 'Compactness'
    ])
    df_features['Classification'] = all_labels
    # Use violin plot for better distribution visualization
    df_melted = pd.melt(df_features, id_vars=['Classification'], 
                       var_name='Feature', value_name='Value')
    sns.violinplot(x='Feature', y='Value', hue='Classification',
                   data=df_melted, ax=ax3, split=True, inner='quartile', palette='Set2')
    ax3.set_title('Feature Distribution by Classification', fontsize=16, pad=12)
    ax3.tick_params(axis='x', rotation=25, labelsize=12)
    ax3.tick_params(axis='y', labelsize=12)
    ax3.set_xlabel('Feature', fontsize=14)
    ax3.set_ylabel('Value', fontsize=14)
    ax3.grid(True, axis='y', linestyle=':', alpha=0.6)
    ax3.legend(title='Classification', fontsize=12, title_fontsize=13)
    
    # 4. Summary Statistics
    ax4 = fig.add_subplot(gs[2, :])
    ax4.axis('off')
    summary_text = (
        f"Validation Summary\n\n"
        f"Total Images: {validation_results['image_count']['total']}\n"
        f"Healthy Karyotype: {'Yes' if validation_results['image_count']['is_healthy'] else 'No'}\n"
        f"Missing Chromosomes: {', '.join(validation_results['folder_structure']['missing_chromosomes']) if validation_results['folder_structure']['missing_chromosomes'] else 'None'}\n"
        f"Misclassified Images: {len(misclassified)}\n"
        f"Overall Status: {validation_results['folder_structure']['validation_status']}\n"
        f"\nSex Chromosome Configuration:\n"
        f"X Chromosome: {validation_results['folder_structure']['sex_chromosomes']['X']['image_count']} images\n"
        f"Y Chromosome: {validation_results['folder_structure']['sex_chromosomes']['Y']['image_count']} images"
    )
    ax4.text(0.5, 0.5, summary_text,
             horizontalalignment='center', verticalalignment='center',
             transform=ax4.transAxes, fontsize=15,
             bbox=dict(facecolor='white', edgecolor='black', alpha=0.95, boxstyle='round,pad=1.2'))
    
    # Adjust layout and save
    plt.suptitle('Chromosome Validation Dashboard', fontsize=20, y=0.98)
    plt.tight_layout(pad=3.5)
    
    # Save the dashboard
    dashboard_path = reports_dir / f"validation_dashboard_{timestamp}.png"
    plt.savefig(dashboard_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    return str(dashboard_path)

def generate_report(validation_results, input_dir):
    """
    Generates a comprehensive report of the validation results.
    """
    input_path = Path(input_dir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create reports directory
    reports_dir = input_path.parent / "validation_reports"
    reports_dir.mkdir(exist_ok=True)
    
    # Generate JSON report
    json_path = reports_dir / f"validation_report_{timestamp}.json"
    with open(json_path, 'w') as f:
        json.dump(validation_results, f, indent=4)
    
    # Generate CSV report for image classification results
    if validation_results['reclassification']:
        df = pd.DataFrame(validation_results['reclassification'])
        csv_path = reports_dir / f"classification_results_{timestamp}.csv"
        df.to_csv(csv_path, index=False)
    
    # Generate summary report
    summary = {
        'timestamp': timestamp,
        'input_directory': str(input_path),
        'total_images': validation_results['image_count']['total'],
        'is_healthy_karyotype': validation_results['image_count']['is_healthy'],
        'missing_chromosomes': validation_results['folder_structure']['missing_chromosomes'],
        'sex_chromosome_configuration': validation_results['folder_structure']['sex_chromosomes'],
        'misclassified_images_count': len([r for r in validation_results['reclassification'] if not r['is_correct']]),
        'validation_status': validation_results['folder_structure']['validation_status']
    }
    
    summary_path = reports_dir / f"validation_summary_{timestamp}.json"
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=4)
    
    # Generate visualization dashboard
    dashboard_path = create_visualization_dashboard(validation_results, input_dir)
    
    return str(reports_dir)

def print_summary(validation_results):
    """
    Prints a human-readable summary of the validation results.
    """
    print("\n=== Validation Summary ===")
    print(f"Total Images: {validation_results['image_count']['total']}")
    print(f"Healthy Karyotype: {'Yes' if validation_results['image_count']['is_healthy'] else 'No'}")
    
    if validation_results['folder_structure']['missing_chromosomes']:
        print("\nMissing Chromosomes:")
        for chrom in validation_results['folder_structure']['missing_chromosomes']:
            print(f"- Chromosome {chrom}")
    
    print("\nSex Chromosome Configuration:")
    x_config = validation_results['folder_structure']['sex_chromosomes']['X']
    y_config = validation_results['folder_structure']['sex_chromosomes']['Y']
    print(f"X Chromosome: {x_config['image_count']} images")
    print(f"Y Chromosome: {y_config['image_count']} images")
    
    misclassified = [r for r in validation_results['reclassification'] if not r['is_correct']]
    if misclassified:
        print("\nMisclassified Images:")
        for img in misclassified:
            print(f"- {img['image_path']}")
            print(f"  Current Label: {img['current_label']}")
            print(f"  Predicted Label: {img['predicted_label']}")
    
    print(f"\nOverall Validation Status: {validation_results['folder_structure']['validation_status']}") 