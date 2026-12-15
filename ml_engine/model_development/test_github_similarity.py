
import sys
from pathlib import Path

import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import euclidean_distances

# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from ml_engine.feature_engineering.url_features import extract_url_features

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "url_training_dataset.csv"

df = pd.read_csv(DATA_FILE)

feature_df = pd.DataFrame(
    df["URL"].apply(extract_url_features).tolist()
)

github_features = pd.DataFrame([
    extract_url_features("https://github.com")
])

# Scale features
scaler = StandardScaler()

scaled_data = scaler.fit_transform(feature_df)
scaled_github = scaler.transform(github_features)

distances = euclidean_distances(
    scaled_github,
    scaled_data
)[0]

df["distance"] = distances

df["class_name"] = df["label"].map({
    0: "Phishing",
    1: "Legitimate"
})

print("\nCLOSEST TRAINING EXAMPLES TO GITHUB")
print("=" * 65)

for class_name in ["Legitimate", "Phishing"]:

    print(f"\n{class_name} examples:")

    closest = (
        df[df["class_name"] == class_name]
        .nsmallest(5, "distance")
    )

    print(
        closest[["URL", "distance"]]
        .to_string(index=False)
    )

print("\nSIMILARITY TEST COMPLETED")
