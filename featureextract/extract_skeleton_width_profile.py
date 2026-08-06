import numpy as np
from skimage.morphology import skeletonize

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def extract_skeleton_and_width(mask):
    # mask: binary mask, True for chromosome, False for background
    skeleton = skeletonize(mask)
    coords = np.column_stack(np.where(skeleton))
    width_profile = []
    for y, x in coords:
        # Estimate local direction using neighbors
        y0, y1 = max(0, y-1), min(mask.shape[0], y+2)
        x0, x1 = max(0, x-1), min(mask.shape[1], x+2)
        window = skeleton[y0:y1, x0:x1]
        dy, dx = np.gradient(window.astype(float))
        # If no direction, skip
        if np.sum(dx) == 0 and np.sum(dy) == 0:
            width_profile.append(0)
            continue
        # Perpendicular direction
        perp = np.array([-np.sum(dy), np.sum(dx)])
        if np.linalg.norm(perp) == 0:
            width_profile.append(0)
            continue
        perp = perp / np.linalg.norm(perp)
        # Project left and right
        length = 0
        for sign in [-1, 1]:
            step = 0
            while True:
                yy = int(round(y + sign * perp[0] * step))
                xx = int(round(x + sign * perp[1] * step))
                if (0 <= yy < mask.shape[0]) and (0 <= xx < mask.shape[1]) and mask[yy, xx]:
                    step += 1
                else:
                    break
            length += step
        width_profile.append(length)
    return skeleton, coords, width_profile 