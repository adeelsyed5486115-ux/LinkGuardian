
import sys
from pathlib import Path

import joblib
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "url_training_dataset.csv"

MODELS = {
    "Production Model": PROJECT_ROOT / "models" / "best_model.joblib",
    "Candidate Model": PROJECT_ROOT / "models" / "best_model_candidate.joblib",
}


def get_domain(url):
    from urllib.parse import urlsplit

    url = str(url).strip()

    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    try:
        return (urlsplit(url).hostname or "").lower().removeprefix("www.")
    except ValueError:
        return ""


def load_test_data():
    df = pd.read_csv(DATA_FILE)

    df = df.dropna(subset=["URL", "label"]).drop_duplicates(
        subset=["URL"]
    ).copy()

    df["URL"] = df["URL"].astype(str)
    df["label"] = df["label"].astype(int)
    df["domain"] = df["URL"].apply(get_domain)

    df = df[df["domain"] != ""].copy()

    X = df["URL"].to_numpy()
    y = df["label"].to_numpy()
    groups = df["domain"].to_numpy()

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    _, test_indices = next(
        splitter.split(X, y, groups)
    )

    return X[test_indices], y[test_indices], groups[test_indices]


def evaluate(name, model, X_test, y_test):
    predictions = model.predict(X_test)

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    phishing_total = cm[0, 0] + cm[0, 1]
    legitimate_total = cm[1, 0] + cm[1, 1]

    false_positive_rate = (
        cm[1, 0] / legitimate_total
        if legitimate_total else 0
    )

    false_negative_rate = (
        cm[0, 1] / phishing_total
        if phishing_total else 0
    )

    results = {
        "Accuracy": accuracy_score(y_test, predictions),
        "Balanced Accuracy": balanced_accuracy_score(
            y_test, predictions
        ),
        "Phishing Precision": precision_score(
            y_test, predictions, pos_label=0, zero_division=0
        ),
        "Phishing Recall": recall_score(
            y_test, predictions, pos_label=0, zero_division=0
        ),
        "Phishing F1": f1_score(
            y_test, predictions, pos_label=0, zero_division=0
        ),
        "Macro F1": f1_score(
            y_test, predictions, average="macro", zero_division=0
        ),
        "False Positive Rate": false_positive_rate,
        "False Negative Rate": false_negative_rate,
    }

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    for metric, value in results.items():
        print(f"{metric}: {value:.4f} ({value * 100:.2f}%)")

    print("\nConfusion Matrix:")
    print(cm)

    return results


def main():
    print("\nLINK GUARDIAN - MODEL COMPARISON")
    print("=" * 60)

    X_test, y_test, test_domains = load_test_data()

    print("Test URLs:", len(X_test))
    print("Test domains:", len(set(test_domains)))
    print("Phishing URLs:", (y_test == 0).sum())
    print("Legitimate URLs:", (y_test == 1).sum())

    all_results = {}

    for name, path in MODELS.items():
        if not path.exists():
            print(f"\nModel file missing: {path}")
            continue

        print(f"\nLoading {name}...")
        model = joblib.load(path)

        all_results[name] = evaluate(
            name, model, X_test, y_test
        )

    if len(all_results) == 2:
        print("\n" + "=" * 60)
        print("FINAL COMPARISON")
        print("=" * 60)

        comparison = pd.DataFrame(all_results).T
        print(comparison.round(4).to_string())

    print("\nCOMPARISON COMPLETED")
    print("No model files were modified.")


if __name__ == "__main__":
    main()
