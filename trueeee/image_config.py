# Image enhancement parameters
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

CONTRAST_FACTOR = 1.5  # Factor for contrast enhancement
ENHANCED_FOLDER = "enhanced"  # Name of the folder to save enhanced images 