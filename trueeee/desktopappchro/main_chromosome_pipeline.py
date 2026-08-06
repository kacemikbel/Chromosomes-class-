import subprocess
import sys
import os

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

steps = [
    ("[1/3] Verticalizing and resizing chromosomes...", "verticalize_and_resize.py"),
    ("[2/3] Classifying chromosomes...", "classify_chromosomes.py"),
    ("[3/3] Making chromosomes transparent...", "make_transparent.py"),
]

for msg, script in steps:
    # print(msg)
    ret = subprocess.run([sys.executable, script])
    if ret.returncode != 0:
        # print(f"❌ Error in {script}. Aborting.")
        sys.exit(1)

# print("🎉 All chromosome images processed, classified, and made transparent!") 