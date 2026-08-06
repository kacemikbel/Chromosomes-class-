import os
import json
import pandas as pd
from pathlib import Path
import shutil
from folder_validator import validate_folder_structure
from image_counter import count_images
from reclassifier import reclassify_images
from report_generator import generate_report
from anomaly_database import check_numerical_anomalies
from feature_extractor import extract_features
import numpy as np
import joblib

# Chromosome groupings for karyotype validation
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

CHROM_GROUPS = {
    "A": ["1", "2", "3"],
    "B": ["4", "5"],
    "C": ["6", "7", "8", "9", "10", "11", "12", "X"],
    "D": ["13", "14", "15"],
    "E": ["16", "17", "18"],
    "F": ["19", "20"],
    "G": ["21", "22", "Y"]
}

class ChromosomeValidator:
    def __init__(self, input_dir, model_path):
        self.input_dir = Path(input_dir)
        self.model_path = Path(model_path)
        
        # Verify paths
        if not self.input_dir.exists():
            raise FileNotFoundError(f"Input directory not found: {self.input_dir}")
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
            
        self.validation_results = {
            'folder_structure': {},
            'image_count': {},
            'reclassification': [],
            'missing_chromosomes': [],
            'misclassified_images': [],
            'anomalies': [],
            'group_anomalies': []
        }

    def run_validation(self):
        try:
            # 1. Validate folder structure
            print("Validating folder structure...")
            folder_validation = validate_folder_structure(self.input_dir)
            self.validation_results['folder_structure'] = folder_validation

            # 2. Count images
            print("Counting images...")
            image_count = count_images(self.input_dir)
            self.validation_results['image_count'] = image_count

            # 2b. Run misplaced autosome fixer (fix until nothing more can be fixed)
            self.fix_misplaced_autosomes()

            # 2c. Re-count images after all corrections
            image_count = count_images(self.input_dir)
            self.validation_results['image_count'] = image_count

            # 2d. Always do a fresh recount before group anomaly check
            image_count = count_images(self.input_dir)
            self.validation_results['image_count'] = image_count
            self.validation_results['group_anomalies'] = []
            if not self.validate_sex_chromosomes_and_groups(image_count['per_chromosome']):
                print("Sex chromosome or group anomaly detected. Please review and correct.")
                if self.validation_results['group_anomalies']:
                    print("Group anomalies:")
                    for a in self.validation_results['group_anomalies']:
                        print("-", a)

            # 2e. Only now check for chromosome anomalies
            print("Checking for chromosome anomalies...")
            anomalies = check_numerical_anomalies(image_count['per_chromosome'])
            self.validation_results['anomalies'] = anomalies
            if anomalies:
                print("Detected anomalies:")
                for anomaly in anomalies:
                    print(f"- {anomaly['name']}: {anomaly['description']}")
            else:
                print("No known numerical anomalies detected.")

            # 3. Reclassify images
            print("Reclassifying images...")
            reclassification_results = reclassify_images(self.input_dir, self.model_path)
            self.validation_results['reclassification'] = reclassification_results

            # 4. Interactive correction for misclassified images
            self.interactive_correction()

            # 5. Generate report
            print("Generating reports...")
            report_path = generate_report(self.validation_results, self.input_dir)
            
            return self.validation_results, report_path
        except Exception as e:
            print(f"Error during validation: {str(e)}")
            raise

    def validate_sex_chromosomes_and_groups(self, per_chrom):
        """
        Validate sex chromosomes and chromosome group sums against healthy karyotype expectations.
        Returns True if healthy, False otherwise. Adds explanations to validation_results.
        """
        x_count = per_chrom.get('X', 0)
        y_count = per_chrom.get('Y', 0)
        group_sums = {g: sum(per_chrom.get(c, 0) for c in chroms) for g, chroms in CHROM_GROUPS.items()}
        # Expected group sums for healthy karyotypes
        expected_female = {'A': 6, 'B': 4, 'C': 16, 'D': 6, 'E': 6, 'F': 4, 'G': 4}
        expected_male = {'A': 6, 'B': 4, 'C': 15, 'D': 6, 'E': 6, 'F': 4, 'G': 5}
        # Check for healthy female
        if x_count == 2 and y_count == 0:
            for g in expected_female:
                if group_sums[g] != expected_female[g]:
                    self.validation_results['group_anomalies'].append(f"Group {g} sum {group_sums[g]} != expected {expected_female[g]} (female)")
            if not self.validation_results['group_anomalies']:
                print("Detected healthy female karyotype (46, XX). Proceeding to autosome validation.")
                return True
            else:
                print("Group anomalies detected for female:")
                for a in self.validation_results['group_anomalies']:
                    print("-", a)
                return False
        # Check for healthy male
        elif x_count == 1 and y_count == 1:
            for g in expected_male:
                if group_sums[g] != expected_male[g]:
                    self.validation_results['group_anomalies'].append(f"Group {g} sum {group_sums[g]} != expected {expected_male[g]} (male)")
            if not self.validation_results['group_anomalies']:
                print("Detected healthy male karyotype (46, XY). Proceeding to autosome validation.")
                return True
            else:
                print("Group anomalies detected for male:")
                for a in self.validation_results['group_anomalies']:
                    print("-", a)
                return False
        # Handle other sex chromosome counts
        else:
            explanation = f"Sex chromosome anomaly: X count = {x_count}, Y count = {y_count}. "
            if x_count == 1 and y_count == 0:
                explanation += "Possible Turner syndrome (XO) or misplaced X."
            elif x_count == 2 and y_count == 1:
                explanation += "Possible Klinefelter syndrome (XXY) or misplaced X."
            elif x_count == 1 and y_count == 2:
                explanation += "Possible XYY syndrome or misplaced Y."
            elif x_count == 2 and y_count == 2:
                explanation += "Possible XXYY syndrome or misplaced X/Y."
            else:
                explanation += "Unusual sex chromosome configuration."
            print(explanation)
            self.validation_results['group_anomalies'].append(explanation)
            return False

    def fix_misplaced_autosomes(self):
        """
        For every folder with 3 images, first try to move an image to an underfull folder (model-guided, then feature distance).
        Only if no moves are possible, try to delete an outlier using the 1.2x skeleton length threshold, prioritizing deletion of images ending with 'c'.
        After each correction (move or delete), re-evaluate and only process folders still in error. Repeat until all folders have 2 images or no more corrections can be made.
        """
        print("\nChecking for misplaced autosomes (model-guided correction until healthy or no further corrections)...")
        model = joblib.load(str(self.model_path))
        print("Model loaded successfully.")
        rejected_moves = set()  # Track rejected moves to prevent repeated suggestions
        
        while True:
            # Always recount before each loop
            image_count = count_images(self.input_dir)
            self.validation_results['image_count'] = image_count
            per_chrom = image_count['per_chromosome']
            problem_chroms = [chrom for chrom in [str(i) for i in range(1, 23)] if per_chrom.get(chrom, 0) != 2]
            if not problem_chroms:
                print("All autosome folders have 2 images. No misplaced autosomes detected.")
                break
            print(f"Autosome folders with incorrect image count: {problem_chroms}")
            img_info = []  # List of (chrom, img_path, features, model_pred)
            for chrom in problem_chroms:
                chrom_folder = self.input_dir / chrom
                if not chrom_folder.exists():
                    continue
                for img_path in chrom_folder.glob('*'):
                    if img_path.is_file() and img_path.suffix.lower() in {'.png', '.jpg', '.jpeg', '.bmp', '.tif'}:
                        try:
                            features = extract_features(str(img_path))
                            print(f"Predicting label for image: {img_path}")
                            pred = model.predict([features])[0]
                            print(f"Model prediction for {img_path}: {pred}")
                            img_info.append((chrom, img_path, features, str(pred)))
                        except Exception as e:
                            print(f"Could not extract features or predict for {img_path}: {e}")
            # 1. Try to move images (prioritize moving before deleting)
            overfull = [chrom for chrom in problem_chroms if per_chrom.get(chrom, 0) == 3]
            underfull = [chrom for chrom in problem_chroms if per_chrom.get(chrom, 0) == 1]
            # Find the single best move across all overfull folders
            best_move = None
            best_dist = float('inf')
            # First check model predictions
            for over_chrom in overfull:
                over_imgs = [(p, f, pred) for c, p, f, pred in img_info if c == over_chrom]
                for under_chrom in underfull:
                    for over_p, over_f, over_pred in over_imgs:
                        if over_pred == under_chrom:
                            # Skip if this move was already rejected
                            if (str(over_p), under_chrom) in rejected_moves:
                                continue
                            # Calculate distance to target folder's images
                            under_imgs = [(p, f) for c, p, f, _ in img_info if c == under_chrom]
                            if under_imgs:
                                min_dist = min(np.linalg.norm(over_f - under_f) for _, under_f in under_imgs)
                                if min_dist < best_dist:
                                    best_dist = min_dist
                                    best_move = (over_p, over_chrom, under_chrom, min_dist)
            # If no model-predicted match, use feature distance
            if not best_move:
                for over_chrom in overfull:
                    over_imgs = [(p, f, pred) for c, p, f, pred in img_info if c == over_chrom]
                    for under_chrom in underfull:
                        under_imgs = [(p, f) for c, p, f, _ in img_info if c == under_chrom]
                        for over_p, over_f, _ in over_imgs:
                            # Skip if this move was already rejected
                            if (str(over_p), under_chrom) in rejected_moves:
                                continue
                            for under_p, under_f in under_imgs:
                                dist = np.linalg.norm(over_f - under_f)
                                if dist < best_dist:
                                    best_dist = dist
                                    best_move = (over_p, over_chrom, under_chrom, dist)
            # Suggest the single best move
            if best_move:
                over_p, over_chrom, under_chrom, dist = best_move
                print(f"Suggesting {over_p} to move to {under_chrom} (distance: {dist:.2f})")
                user_input = input(f"Move {over_p} to folder {under_chrom}? (yes/no/stop): ").strip().lower()
                if user_input == 'yes':
                    new_folder = self.input_dir / under_chrom
                    new_folder.mkdir(exist_ok=True)
                    # Find the next available letter suffix in the target folder
                    existing_files = [f.stem for f in new_folder.glob(f"{under_chrom}*.png")]
                    used_suffixes = set()
                    for stem in existing_files:
                        if len(stem) > len(under_chrom):
                            suffix = stem[len(under_chrom)]
                            used_suffixes.add(suffix)
                    # Try 'a', then 'b', then 'c', ...
                    for letter in 'abcdefghijklmnopqrstuvwxyz':
                        if letter not in used_suffixes:
                            next_suffix = letter
                            break
                    else:
                        next_suffix = 'z'  # fallback if all used
                    new_name = f"{under_chrom}{next_suffix}{over_p.suffix}"
                    new_path = new_folder / new_name
                    try:
                        shutil.move(str(over_p), str(new_path))
                        print(f"Moved {over_p} -> {new_path}")
                        self.validation_results['image_count']['per_chromosome'][over_chrom] -= 1
                        self.validation_results['image_count']['per_chromosome'][under_chrom] += 1
                        # After move, recount and break if all folders are healthy
                        image_count = count_images(self.input_dir)
                        self.validation_results['image_count'] = image_count
                        per_chrom = image_count['per_chromosome']
                        if all(per_chrom.get(str(i), 0) == 2 for i in range(1, 23)):
                            print("All autosome folders have 2 images. No misplaced autosomes detected.")
                            return
                        continue  # Re-evaluate after move
                    except Exception as e:
                        print(f"Failed to move image: {e}")
                elif user_input == 'stop':
                    print("Stopping misplaced autosome fixer.")
                    return
                else:
                    print("Image left in original folder.")
                    rejected_moves.add((str(over_p), under_chrom))
                continue  # After any move, re-evaluate
            # 2. If no moves possible, try to delete outlier in each overfull folder (prioritize *c)
            deleted = False
            for chrom in problem_chroms:
                chrom_imgs = [(p, f) for c, p, f, _ in img_info if c == chrom]
                if len(chrom_imgs) == 3:
                    skels = [(p, f[1]) for p, f in chrom_imgs]
                    skels_sorted = sorted(skels, key=lambda x: x[1])
                    min_img, min_val = skels_sorted[0]
                    mid_img, mid_val = skels_sorted[1]
                    max_img, max_val = skels_sorted[2]
                    candidates = []
                    if max_val > 1.2 * mid_val:
                        candidates.append((max_img, max_val, 'max'))
                    if min_val < mid_val / 1.2:
                        candidates.append((min_img, min_val, 'min'))
                    c_candidate = None
                    for img, val, typ in candidates:
                        if img.stem.lower().endswith('c'):
                            c_candidate = (img, val, typ)
                            break
                    if c_candidate:
                        img, val, typ = c_candidate
                        print(f"Deleting prioritized outlier image {img} from folder {chrom} (skeleton length {val}, ends with 'c')")
                        try:
                            os.remove(img)
                            print(f"Deleted {img}")
                            self.validation_results['image_count']['per_chromosome'][chrom] -= 1
                            deleted = True
                            # After deletion, recount and break if all folders are healthy
                            image_count = count_images(self.input_dir)
                            self.validation_results['image_count'] = image_count
                            per_chrom = image_count['per_chromosome']
                            if all(per_chrom.get(str(i), 0) == 2 for i in range(1, 23)):
                                print("All autosome folders have 2 images. No misplaced autosomes detected.")
                                return
                            break
                        except Exception as e:
                            print(f"Failed to delete image: {e}")
                    elif candidates:
                        img, val, typ = candidates[0]
                        print(f"Deleting outlier image {img} from folder {chrom} (skeleton length {val})")
                        try:
                            os.remove(img)
                            print(f"Deleted {img}")
                            self.validation_results['image_count']['per_chromosome'][chrom] -= 1
                            deleted = True
                            # After deletion, recount and break if all folders are healthy
                            image_count = count_images(self.input_dir)
                            self.validation_results['image_count'] = image_count
                            per_chrom = image_count['per_chromosome']
                            if all(per_chrom.get(str(i), 0) == 2 for i in range(1, 23)):
                                print("All autosome folders have 2 images. No misplaced autosomes detected.")
                                return
                            break
                        except Exception as e:
                            print(f"Failed to delete image: {e}")
            if deleted:
                continue  # Re-evaluate after deletion (fresh recount at top of loop)
            print("No further suggestions for misplaced autosomes.")
            break

    def interactive_correction(self):
        """
        For each misclassified image, ask the user if they want to move it to the predicted folder.
        """
        misclassified = [r for r in self.validation_results['reclassification'] if not r['is_correct']]
        if not misclassified:
            print("No misclassified images to correct.")
            return
        print(f"\nFound {len(misclassified)} misclassified images. Starting interactive correction...")
        for result in misclassified:
            img_path = result['image_path']
            current_label = result['current_label']
            predicted_label = result['predicted_label']
            print(f"\nImage: {img_path}")
            print(f"Current label: {current_label}")
            print(f"Predicted label: {predicted_label}")
            user_input = input("Move this image to the predicted folder? (yes/no): ").strip().lower()
            if user_input == 'yes':
                # Determine new folder and path
                new_folder = os.path.join(os.path.dirname(os.path.dirname(img_path)), str(predicted_label))
                os.makedirs(new_folder, exist_ok=True)
                new_path = os.path.join(new_folder, os.path.basename(img_path))
                try:
                    shutil.move(img_path, new_path)
                    print(f"Moved {img_path} -> {new_path}")
                    # Update the image_path in the result for accurate reporting
                    result['image_path'] = new_path
                    result['current_label'] = predicted_label
                except Exception as e:
                    print(f"Failed to move image: {e}")
            else:
                print("Image left in original folder.")

def main():
    try:
        # Configuration
        input_directory = r"C:\Users\safwe\Desktop\featureextract\ready_to_display"
        model_path = r"C:\Users\safwe\Desktop\randomForestForValidation\chromosome_random_forest.pkl"
        
        print(f"Input directory: {input_directory}")
        print(f"Model path: {model_path}")
        
        # Initialize and run validator
        validator = ChromosomeValidator(input_directory, model_path)
        results, report_path = validator.run_validation()
        
        print(f"Validation complete! Report saved to: {report_path}")
        print("\nSummary:")
        print(f"Total images found: {results['image_count']['total']}")
        print(f"Missing chromosomes: {results['missing_chromosomes']}")
        print(f"Misclassified images: {len(results['misclassified_images'])}")
        if results.get('anomalies'):
            print("Detected anomalies:")
            for anomaly in results['anomalies']:
                print(f"- {anomaly['name']}: {anomaly['description']}")
        if results.get('group_anomalies'):
            print("Group anomalies:")
            for a in results['group_anomalies']:
                print("-", a)
        else:
            print("No known numerical anomalies detected.")
    except Exception as e:
        print(f"Error: {str(e)}")
        raise

if __name__ == "__main__":
    main() 