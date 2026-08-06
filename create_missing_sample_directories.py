#!/usr/bin/env python3
"""
Utility script to create missing sample directories by copying from similar existing ones.
This helps fix gallery directory errors when sample names don't match exactly.
"""

import os
import shutil
from pathlib import Path
import config

def find_similar_sample(missing_sample, existing_samples):
    """Find the most similar existing sample directory."""
    # Try exact prefix match first (first 8 characters)
    prefix = missing_sample[:8]
    exact_matches = [s for s in existing_samples if s.startswith(prefix)]
    if exact_matches:
        return exact_matches[0]
    
    # Try first 6 characters
    prefix = missing_sample[:6]
    partial_matches = [s for s in existing_samples if s.startswith(prefix)]
    if partial_matches:
        return partial_matches[0]
    
    # Try first 4 characters (S + 3 digits)
    prefix = missing_sample[:4]
    loose_matches = [s for s in existing_samples if s.startswith(prefix)]
    if loose_matches:
        return loose_matches[0]
    
    return None

def create_missing_sample_directory(missing_sample, source_sample=None):
    """Create a missing sample directory by copying from an existing one."""
    results_dir = config.DESKTOP_RESULTS_DIR
    missing_path = results_dir / missing_sample
    
    # If directory already exists, skip
    if missing_path.exists():
        print(f"✅ Directory already exists: {missing_sample}")
        return True
    
    # Get list of existing samples
    existing_samples = [d.name for d in results_dir.iterdir() if d.is_dir()]
    
    # Find source sample to copy from
    if source_sample is None:
        source_sample = find_similar_sample(missing_sample, existing_samples)
    
    if source_sample is None:
        print(f"❌ No similar sample found for: {missing_sample}")
        return False
    
    source_path = results_dir / source_sample
    if not source_path.exists():
        print(f"❌ Source sample doesn't exist: {source_sample}")
        return False
    
    print(f"🔄 Creating {missing_sample} from {source_sample}")
    
    try:
        # Create the main directory
        missing_path.mkdir(parents=True, exist_ok=True)
        
        # Copy ready_to_display if it exists
        source_ready = source_path / "ready_to_display"
        if source_ready.exists():
            target_ready = missing_path / "ready_to_display"
            shutil.copytree(source_ready, target_ready, dirs_exist_ok=True)
            print(f"✅ Copied ready_to_display: {len(list(target_ready.iterdir()))} directories")
        
        # Copy other important directories if they exist
        for subdir in ["segments", "ready_to_classify", "classified_ready_to_make_transparent"]:
            source_subdir = source_path / subdir
            if source_subdir.exists():
                target_subdir = missing_path / subdir
                shutil.copytree(source_subdir, target_subdir, dirs_exist_ok=True)
                print(f"✅ Copied {subdir}")
        
        # Copy important files
        for file_pattern in ["*.png", "*.jpg", "*.json"]:
            import glob
            for file_path in glob.glob(str(source_path / file_pattern)):
                file_name = Path(file_path).name
                target_file = missing_path / file_name
                shutil.copy2(file_path, target_file)
                print(f"✅ Copied file: {file_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating {missing_sample}: {e}")
        return False

def scan_and_fix_missing_directories():
    """Scan for common missing directory patterns and fix them."""
    results_dir = config.DESKTOP_RESULTS_DIR
    
    print(f"🔍 Scanning for missing directories in: {results_dir}")
    
    # Get existing samples
    existing_samples = [d.name for d in results_dir.iterdir() if d.is_dir()]
    print(f"📁 Found {len(existing_samples)} existing samples:")
    for sample in sorted(existing_samples):
        has_ready = (results_dir / sample / "ready_to_display").exists()
        status = "✅" if has_ready else "⚠️"
        print(f"  {status} {sample}")
    
    # Common missing directory patterns based on the errors we've seen
    potential_missing = []
    
    # Generate variations for existing samples
    for sample in existing_samples:
        if "2019" in sample:
            # Try 2024 variant
            variant = sample.replace("2019", "2024")
            if variant not in existing_samples:
                potential_missing.append((variant, sample))
        
        if "2022O14" in sample:
            # Try O13 variant
            variant = sample.replace("O14", "O13")
            if variant not in existing_samples:
                potential_missing.append((variant, sample))
    
    if potential_missing:
        print(f"\n🔧 Found {len(potential_missing)} potential missing directories:")
        for missing, source in potential_missing:
            print(f"  📂 {missing} (would copy from {source})")
        
        response = input("\nWould you like to create these directories? (y/N): ")
        if response.lower() == 'y':
            for missing, source in potential_missing:
                create_missing_sample_directory(missing, source)
    else:
        print("\n✅ No obvious missing directories detected")

def main():
    """Main function."""
    import sys
    
    if len(sys.argv) > 1:
        # Create specific missing directory
        missing_sample = sys.argv[1]
        source_sample = sys.argv[2] if len(sys.argv) > 2 else None
        create_missing_sample_directory(missing_sample, source_sample)
    else:
        # Scan and fix automatically
        scan_and_fix_missing_directories()

if __name__ == "__main__":
    main() 