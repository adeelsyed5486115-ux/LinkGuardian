
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from ml_engine.feature_engineering.url_features import URLFeatureExtractor
from ml_engine.model_development.model_saver import save_model


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "url_training_dataset.csv"


def get_domain(url):

    url = str(url).strip()

    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    try:
        hostname = urlsplit(url).hostname or ""
        return hostname.lower().removeprefix("www.")

    except ValueError:
        return ""


def load_dataset():

    print("Loading dataset...")

    df = pd.read_csv(DATA_FILE)

    df = df.dropna(subset=["URL", "label"]).drop_duplicates(
        subset=["URL"]
    ).copy()

    df["URL"] = df["URL"].astype(str)
    df["label"] = df["label"].astype(int)

    df["domain"] = df["URL"].apply(get_domain)

    df = df[df["domain"] != ""].copy()

    if not set(df["label"].unique()).issubset({0, 1}):
        raise ValueError("Labels must be 0 (Phishing) or 1 (Legitimate).")

    print("\nDataset shape:", df.shape)

    print("\nLabel distribution:")
    print(
        df["label"]
        .value_counts()
        .rename(index={0: "Phishing", 1: "Legitimate"})
    )

    print("\nUnique hostnames:", df["domain"].nunique())

    return df


def create_models():

    return {

        "Logistic Regression": Pipeline([
            ("features", URLFeatureExtractor()),
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(
                max_iter=1500,
                class_weight="balanced",
                random_state=42
            ))
        ]),

        "Random Forest": Pipeline([
            ("features", URLFeatureExtractor()),
            ("model", RandomForestClassifier(
                n_estimators=150,
                max_depth=20,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1
            ))
        ]),

        "Extra Trees": Pipeline([
            ("features", URLFeatureExtractor()),
            ("model", ExtraTreesClassifier(
                n_estimators=150,
                max_depth=20,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1
            ))
        ])

    }


def evaluate_model(model, X_test, y_test):

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    balanced_accuracy = balanced_accuracy_score(
        y_test,
        predictions
    )

    phishing_precision = precision_score(
        y_test,
        predictions,
        pos_label=0,
        zero_division=0
    )

    phishing_recall = recall_score(
        y_test,
        predictions,
        pos_label=0,
        zero_division=0
    )

    phishing_f1 = f1_score(
        y_test,
        predictions,
        pos_label=0,
        zero_division=0
    )

    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    # Actual legitimate URLs incorrectly classified as phishing
    false_positives = cm[1, 0]

    legitimate_total = cm[1, 0] + cm[1, 1]

    false_positive_rate = (
        false_positives / legitimate_total
        if legitimate_total > 0
        else 0
    )

    print("\nAccuracy:", round(accuracy, 4))

    print(
        "Balanced Accuracy:",
        round(balanced_accuracy, 4)
    )

    print(
        "Phishing Precision:",
        round(phishing_precision, 4)
    )

    print(
        "Phishing Recall:",
        round(phishing_recall, 4)
    )

    print(
        "Phishing F1:",
        round(phishing_f1, 4)
    )

    print(
        "Macro F1:",
        round(macro_f1, 4)
    )

    print(
        "False Positive Rate:",
        round(false_positive_rate, 4)
    )

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=[0, 1],
            target_names=["Phishing", "Legitimate"],
            zero_division=0
        )
    )

    print("Confusion Matrix:")
    print(cm)

    return balanced_accuracy, macro_f1


def train_models():

    df = load_dataset()

    X = df["URL"].to_numpy()
    y = df["label"].to_numpy()
    groups = df["domain"].to_numpy()

    # Group-aware and stratified holdout
    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    train_indices, test_indices = next(
        splitter.split(X, y, groups)
    )

    X_train = X[train_indices]
    y_train = y[train_indices]

    X_test = X[test_indices]
    y_test = y[test_indices]

    train_domains = set(groups[train_indices])
    test_domains = set(groups[test_indices])

    overlap = train_domains.intersection(test_domains)

    if overlap:
        raise RuntimeError(
            "Hostname leakage detected between training and testing."
        )

    print("\nTraining records:", len(X_train))
    print("Testing records:", len(X_test))

    print("Training hostnames:", len(train_domains))
    print("Testing hostnames:", len(test_domains))

    print("\nTraining label distribution:")
    print(pd.Series(y_train).value_counts())

    print("\nTesting label distribution:")
    print(pd.Series(y_test).value_counts())

    models = create_models()

    best_model = None
    best_score = -1
    best_macro_f1 = -1
    best_name = ""

    for name, model in models.items():

        print("\n" + "=" * 60)
        print("Training:", name)

        model.fit(X_train, y_train)

        print("\nEvaluation:", name)

        balanced_acc, macro_f1 = evaluate_model(
            model,
            X_test,
            y_test
        )

        # Balanced accuracy is the primary selection metric.
        if (
            balanced_acc > best_score
            or (
                balanced_acc == best_score
                and macro_f1 > best_macro_f1
            )
        ):

            best_score = balanced_acc
            best_macro_f1 = macro_f1
            best_model = model
            best_name = name

    print("\n" + "=" * 60)

    print("Best Candidate:", best_name)

    print(
        "Best Balanced Accuracy:",
        round(best_score, 4)
    )

    print(
        "Best Macro F1:",
        round(best_macro_f1, 4)
    )

    # Save separately. Do not overwrite the current production model.
    save_model(
        best_model,
        filename="best_model_candidate.joblib"
    )

    print("\nCandidate training completed!")

    print(
        "Existing best_model.joblib has NOT been overwritten."
    )


if __name__ == "__main__":
    train_models()
