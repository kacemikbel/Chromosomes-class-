import os
import shutil

# 📁 Source à fusionner
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

src_dir = r"C:\Users\safwe\Desktop\ya rabi\labeled_crops"

# 📁 Destination fusionnée
dst_dir = r"C:\Users\safwe\Desktop\donne\labeled_crops"

# 🔁 Parcourir les sous-dossiers de la source
for class_name in os.listdir(src_dir):
    src_class_path = os.path.join(src_dir, class_name)
    dst_class_path = os.path.join(dst_dir, class_name)

    if not os.path.isdir(src_class_path):
        continue

    # ✅ Créer le dossier destination s'il n'existe pas
    os.makedirs(dst_class_path, exist_ok=True)

    # Copier les fichiers
    for file in os.listdir(src_class_path):
        src_file = os.path.join(src_class_path, file)
        dst_file = os.path.join(dst_class_path, file)

        # 💡 Renommer s’il y a des doublons
        base, ext = os.path.splitext(file)
        counter = 1
        while os.path.exists(dst_file):
            dst_file = os.path.join(dst_class_path, f"{base}_{counter}{ext}")
            counter += 1

        shutil.copy2(src_file, dst_file)

print("✅ Fusion des images par classe terminée !")
