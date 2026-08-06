import os
import shutil

# 📁 Dossier source des noms
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

source_dir = r"C:\Users\safwe\Desktop\ya rabi\matched_pairs"

# 📁 Dossier dans lequel chercher les correspondances
search_dir = r"C:\Users\safwe\Desktop\pfe\donne\karplusjson"

# 📁 Dossier de sortie
output_dir = r"C:\Users\safwe\Desktop\ya rabi"
os.makedirs(output_dir, exist_ok=True)

# 📄 Récupère tous les fichiers dans le dossier source
source_images = [f for f in os.listdir(source_dir) if f.endswith(".jpg")]

matched_count = 0

# 🔁 Boucle sur chaque nom d'image
for img in source_images:
    base_name = os.path.splitext(img)[0]  # exemple: S123456

    # Cherche dans karplusjson un fichier image qui commence par "base_name-"
    for f in os.listdir(search_dir):
        if f.endswith(".jpg") and f.startswith(base_name + "-"):
            json_name = os.path.splitext(f)[0] + ".json"
            img_path = os.path.join(search_dir, f)
            json_path = os.path.join(search_dir, json_name)

            if os.path.exists(json_path):
                # Copier l'image et le JSON
                shutil.copy(img_path, os.path.join(output_dir, f))
                shutil.copy(json_path, os.path.join(output_dir, json_name))
                matched_count += 1
            break  # on passe au prochain

print(f"✅ {matched_count} paires trouvées et copiées dans : {output_dir}")
