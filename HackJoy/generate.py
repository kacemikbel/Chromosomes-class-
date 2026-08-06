import cv2
import numpy as np
import torch
from segment_anything import sam_model_registry, SamPredictor

# === Config
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

model_type = "vit_h"
checkpoint = str(config.SAM_CHECKPOINT)
image_path = r"C:\Users\safwe\Desktop\HackJoy\S892016O111.png"
embedding_path = r"C:\Users\safwe\Desktop\HackJoy\segment_anything\demo\src\assets\data\S892016O111_embedding.npy"

# === Load SAM
sam = sam_model_registry[model_type](checkpoint=checkpoint)
sam.to("cuda")

predictor = SamPredictor(sam)

# === Load and embed image
image = cv2.imread(image_path)
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
predictor.set_image(image)

embedding = predictor.get_image_embedding().cpu().numpy()
np.save(embedding_path, embedding)

print(f"✅ Saved image embedding to: {embedding_path}")
