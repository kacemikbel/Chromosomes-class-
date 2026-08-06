import pandas as pd

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def compute_class_profiles(input_csv, output_csv):
    df = pd.read_csv(input_csv)
    feature_cols = ['Area', 'SkeletonLength', 'MedialAxisLength', 'MeanWidth', 'MaxWidth', 'Compactness']
    grouped = df.groupby('Label')[feature_cols]
    means = grouped.mean().add_suffix('_mean')
    stds = grouped.std().add_suffix('_std')
    profile = pd.concat([means, stds], axis=1)
    profile.reset_index(inplace=True)
    profile.to_csv(output_csv, index=False)
    print(f"Saved class profile stats to {output_csv}")

if __name__ == "__main__":
    input_csv = "chromosome_features.csv"
    output_csv = "chromosome_class_profiles.csv"
    compute_class_profiles(input_csv, output_csv) 