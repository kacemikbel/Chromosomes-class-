import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, ArrowStyle

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

plt.figure(figsize=(18, 5))
ax = plt.gca()
ax.axis('off')

# Define pipeline steps and outputs
steps = [
    ("Metaphase Image\n(input)", "Raw metaphase image"),
    ("YOLOv8 Detection", "Bounding boxes\n(segmentations)"),
    ("SAM Refinement", "Refined contours\n(masks)"),
    ("Preprocessing\n(Skeleton, Resize,\nVerticalize)", "Processed\nchromosome crops"),
    ("YOLOv8 Classifier", "Classified\nchromosome images"),
    ("Make Transparent\n& Organize", "Transparent PNGs\nin folders"),
    ("Karyogram UI", "Standard\nKaryogram"),
    ("Denver System UI", "Denver System\nKaryogram"),
    ("Export", "PNG image\n(exported)")
]

# Box positions
x = [i*2.2 for i in range(len(steps))]
y = [0]*len(steps)

# Draw boxes and labels
for i, ((title, output), xpos) in enumerate(zip(steps, x)):
    # Draw box
    box = FancyBboxPatch((xpos, 0), 2, 1.2, boxstyle="round,pad=0.1", linewidth=2, edgecolor="#3498db", facecolor="#ecf0f1")
    ax.add_patch(box)
    # Step title
    plt.text(xpos+1, 1.05, title, ha='center', va='top', fontsize=12, fontweight='bold', color="#2c3e50")
    # Output label
    plt.text(xpos+1, 0.15, output, ha='center', va='bottom', fontsize=10, color="#7f8c8d")

# Draw arrows with output type
for i in range(len(steps)-1):
    ax.annotate("",
        xy=(x[i+1], 0.6), xycoords='data',
        xytext=(x[i]+2, 0.6), textcoords='data',
        arrowprops=dict(arrowstyle=ArrowStyle("->", head_length=1.2, head_width=0.6), lw=2, color="#34495e")
    )

plt.xlim(-0.5, x[-1]+2.5)
plt.ylim(-0.2, 1.5)
plt.tight_layout()
plt.savefig("pipeline_architecture.png", dpi=200)
plt.show()