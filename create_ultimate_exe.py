#!/usr/bin/env python3
"""
Ultimate PyInstaller Build Script for Chromosome Analyzer
This script creates a comprehensive .exe with all required dependencies and assets.
"""

import os
import subprocess
import sys
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are available."""
    print("🔍 Checking dependencies...")
    
    required_dirs = [
        "desktopappchro",
        "desktopappchro/layout_creation_of_Karyogram", 
        "trueeee",
        "transparent",
        "randomForestForValidation",
        "featureextract"
    ]
    
    missing_dirs = []
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            missing_dirs.append(dir_path)
    
    if missing_dirs:
        print(f"❌ Missing directories: {missing_dirs}")
        return False
    
    # Check for required Python files
    required_files = [
        "config.py",
        "desktopappchro/login.py",
        "desktopappchro/main_window.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    print("✅ All dependencies found!")
    return True

def create_pyinstaller_spec():
    """Create a custom PyInstaller spec file for ultimate control."""
    print("📝 Creating custom PyInstaller spec...")
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['desktopappchro/login.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('config.py', '.'),
        ('desktopappchro', 'desktopappchro'),
        ('trueeee', 'trueeee'),
        ('transparent', 'transparent'), 
        ('randomForestForValidation', 'randomForestForValidation'),
        ('featureextract', 'featureextract'),
        ('Documentation', 'Documentation'),
    ],
    hiddenimports=[
        'PyQt5.QtPrintSupport',
        'cv2',
        'sklearn',
        'sklearn.ensemble',
        'sklearn.tree',
        'sklearn.utils',
        'numpy',
        'pandas',
        'PIL',
        'matplotlib',
        'scipy',
        'joblib',
        'skimage',
        'psutil'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ChromosomeAnalyzer_Ultimate',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
'''
    
    with open('ChromosomeAnalyzer_Ultimate.spec', 'w') as f:
        f.write(spec_content)
    
    print("✅ Spec file created!")

def build_executable():
    """Build the ultimate executable."""
    print("🔨 Building executable...")
    
    try:
        # Clean previous builds
        subprocess.run([sys.executable, '-m', 'PyInstaller', '--clean', 'ChromosomeAnalyzer_Ultimate.spec'], 
                      check=True, capture_output=False)
        
        print("✅ Build completed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        return False

def create_launcher_script():
    """Create a simple launcher script for better user experience."""
    print("📄 Creating launcher script...")
    
    launcher_content = '''@echo off
title Chromosome Analyzer
echo Starting Chromosome Analyzer...
echo Please wait while the application loads...
echo.

REM Check if the exe exists
if not exist "ChromosomeAnalyzer_Ultimate.exe" (
    echo ERROR: ChromosomeAnalyzer_Ultimate.exe not found!
    echo Please ensure the executable is in the same directory as this launcher.
    pause
    exit /b 1
)

REM Start the application
start "" "ChromosomeAnalyzer_Ultimate.exe"

REM Wait a moment and then close this window
timeout /t 3 /nobreak >nul
exit
'''
    
    with open('Start_ChromosomeAnalyzer.bat', 'w') as f:
        f.write(launcher_content)
    
    print("✅ Launcher script created!")

def create_readme():
    """Create a README file for the distribution."""
    print("📖 Creating README...")
    
    readme_content = '''# Chromosome Analyzer - Executable Distribution

## Quick Start
1. Double-click "Start_ChromosomeAnalyzer.bat" to launch the application
2. Or directly run "ChromosomeAnalyzer_Ultimate.exe"

## System Requirements
- Windows 10 or higher
- At least 4GB RAM
- 2GB free disk space

## Features
✅ Complete chromosome detection and analysis pipeline
✅ Interactive karyogram creation
✅ Manual bounding box editing
✅ Classification and validation tools
✅ Denver karyogram system support
✅ Gallery visualization
✅ Background image support

## Troubleshooting
- If the application doesn't start, try running as administrator
- Ensure your antivirus is not blocking the executable
- Check that you have sufficient disk space for processing

## Support
If you encounter any issues, please check the console output for error messages.

Built with PyInstaller and includes all necessary dependencies.
'''
    
    with open('README.txt', 'w') as f:
        f.write(readme_content)
    
    print("✅ README created!")

def main():
    """Main build process."""
    print("🚀 Starting Ultimate Chromosome Analyzer Build Process")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Build aborted due to missing dependencies!")
        return False
    
    # Create spec file
    create_pyinstaller_spec()
    
    # Build executable
    if not build_executable():
        print("❌ Build failed!")
        return False
    
    # Create additional files
    create_launcher_script()
    create_readme()
    
    print("🎉 Ultimate build completed successfully!")
    print("📁 Check the 'dist' folder for your executable")
    print("🚀 Use 'Start_ChromosomeAnalyzer.bat' for easy launching")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 