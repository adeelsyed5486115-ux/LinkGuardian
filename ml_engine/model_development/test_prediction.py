
import numpy as np
import pandas as pd

from sklearn.preprocessing import StandardScaler

from ml_engine.model_development.model_saver import load_model
from ml_engine.feature_engineering.url_features import URLFeatureExtractor


DATA_FILE = "data/processed/url_training_dataset.csv"


def diagnose_model():

    model = load_model()
    classifier = model.named_steps["model"]
    extractor = model.named_steps["features"]

    df = pd.read_csv(DATA_FILE)

    print("\nRANDOM FOREST DIAGNOSTICS")
    print("=" * 70)

    # Extract features from dataset
    X = extractor.transform(df["URL"])
    feature_names = extractor.get_feature_names_out()

    # Standardize features for distance comparison
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    test_urls = [
        "https://www.google.com/",
        "https://www.wikipedia.org/",
        "https://www.microsoft.com/"
    ]

    for url in test_urls:

        print("\n" + "=" * 70)
        print("URL:", url)

        test_features = extractor.transform([url])

        prediction = int(model.predict([url])[0])
        probabilities = model.predict_proba([url])[0]

        print("\nFinal Prediction:",
              "Phishing" if prediction == 0 else "Legitimate")

        print("Class Probabilities:", probabilities)

        # Individual tree voting
        tree_votes = np.array([
            tree.predict(test_features)[0]
            for tree in classifier.estimators_
        ])

        phishing_votes = np.sum(tree_votes == 0)
        legitimate_votes = np.sum(tree_votes == 1)

        print("\nTREE VOTING")
        print("Total Trees:", len(classifier.estimators_))
        print("Phishing Votes:", phishing_votes)
        print("Legitimate Votes:", legitimate_votes)

        # Find nearest dataset URLs
        test_scaled = scaler.transform(test_features)

        distances = np.linalg.norm(
            X_scaled - test_scaled,
            axis=1
        )

        nearest_indices = np.argsort(distances)[:8]

        nearest = df.iloc[nearest_indices].copy()
        nearest["Distance"] = distances[nearest_indices]

        nearest["Actual Label"] = nearest["label"].map({
            0: "Phishing",
            1: "Legitimate"
        })

        print("\n8 CLOSEST DATASET URLS")
        print(
            nearest[
                ["URL", "Actual Label", "Distance"]
            ].to_string(index=False)
        )


if __name__ == "__main__":
    diagnose_model()
