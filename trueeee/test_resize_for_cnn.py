import torch
import torchvision.transforms as transforms
from PIL import Image
import torch.nn as nn
import shutil
from pathlib import Path
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# === CNN definition
class ChromosomeCNN(nn.Module):
    def __init__(self, num_classes):
        super(ChromosomeCNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        self.fc1 = nn.Linear(64 * 32 * 32, 256)
        self.fc2 = nn.Linear(256, num_classes)

    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))
        x = self.pool(torch.relu(self.conv2(x)))
        x = x.view(-1, 64 * 32 * 32)
        x = torch.relu(self.fc1(x))
        x = self.fc2(x)
        return x

# === Labels
chrom_order = [str(i) for i in range(1, 23)] + ['X', 'Y']

# === Load model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = ChromosomeCNN(num_classes=len(chrom_order)).to(device)
model.load_state_dict(torch.load(str(config.BEST_MODEL_PTH)))
model.eval()
print(f"✅ Model loaded on: {device}")

# === Transform (must match training)
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.5,), (0.5,))
])

# === Paths
input_dir = config.SEGMENTS_PADDED_DIR
output_dir = config.CLASSIFIED_DIR
output_dir.mkdir(parents=True, exist_ok=True)

# === Predict and copy to folders
for img_path in input_dir.glob("*.png"):
    image = Image.open(img_path).convert("RGB")
    tensor = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        output = model(tensor)
        pred_idx = output.argmax(dim=1).item()
        label = chrom_order[pred_idx]

    # === Create label folder and copy image
    label_folder = output_dir / label
    label_folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(img_path, label_folder / img_path.name)

    print(f"📦 {img_path.name} → Chromosome {label} → saved to {label_folder}")
