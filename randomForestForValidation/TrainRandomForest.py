import pandas as pd
from pymongo import MongoClient
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

# === 1. Connect to MongoDB and Load Data ===
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

client = MongoClient("mongodb://localhost:27017/")
db = client["chromosome_db"]
collection = db["features_grouped"]

X = []  # feature vectors
y = []  # labels

for doc in collection.find():
    label = doc["chromosome"]
    for feature_set in doc["features"]:
        X.append([
            feature_set["area"],
            feature_set["skeleton_length"],
            feature_set["medial_axis"],
            feature_set["mean_width"],
            feature_set["max_width"],
            feature_set["compactness"]
        ])
        y.append(label)

print(f"✅ Loaded {len(X)} samples from MongoDB.")

# === 2. Train/Test Split ===
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# === 3. Train Random Forest Model ===
clf = RandomForestClassifier(n_estimators=150, max_depth=20, random_state=42)
clf.fit(X_train, y_train)

# === 4. Evaluate the Model ===
y_pred = clf.predict(X_test)

print("\n🎯 Accuracy:", accuracy_score(y_test, y_pred))
print("\n📊 Classification Report:\n", classification_report(y_test, y_pred))

# === 5. Visualize Confusion Matrix ===
cm = confusion_matrix(y_test, y_pred, labels=clf.classes_)

plt.figure(figsize=(12, 8))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=clf.classes_, yticklabels=clf.classes_)
plt.xlabel("Predicted")
plt.ylabel("True")
plt.title("Confusion Matrix - Chromosome Classification")
plt.tight_layout()
plt.show()

# === 6. Save the Trained Model ===
joblib.dump(clf, "chromosome_random_forest.pkl")
print("\n💾 Model saved as chromosome_random_forest.pkl")
