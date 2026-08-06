import pandas as pd
from pymongo import MongoClient
from collections import defaultdict

# === Load your full CSV ===
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

csv_path = r"C:\Users\safwe\Desktop\randomForestForValidation\numeracalldatabse\chromosome_features.csv"
df = pd.read_csv(csv_path, dtype={"Label": str})
df = df.drop_duplicates(subset="ImagePath", keep="first")  # Clean duplicate paths

# === Group feature data by chromosome label ===
grouped_data = defaultdict(list)

for _, row in df.iterrows():
    chrom = row["Label"]
    grouped_data[chrom].append({
        "area": float(row["Area"]),
        "skeleton_length": float(row["SkeletonLength"]),
        "medial_axis": float(row["MedialAxisLength"]),
        "mean_width": float(row["MeanWidth"]),
        "max_width": float(row["MaxWidth"]),
        "compactness": float(row["Compactness"])
    })

# === Connect to MongoDB ===
client = MongoClient("mongodb://localhost:27017/")
db = client["chromosome_db"]
features_col = db["features_grouped"]
features_col.drop()  # Clear any old data

# === Insert grouped data ===
for chrom_label, features in grouped_data.items():
    doc = {
        "chromosome": chrom_label,
        "features": features
    }
    features_col.insert_one(doc)

print("✅ All chromosome features (1–22, X, Y) inserted into MongoDB successfully.")
