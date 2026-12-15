
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


def evaluate_model(model, X_test, y_test):
    """Evaluate a trained classification model."""

    predictions = model.predict(X_test)

    print("\n========== MODEL EVALUATION ==========")

    print("Accuracy:", round(
        accuracy_score(y_test, predictions), 4
    ))

    print("Precision:", round(
        precision_score(y_test, predictions, zero_division=0), 4
    ))

    print("Recall:", round(
        recall_score(y_test, predictions, zero_division=0), 4
    ))

    print("F1 Score:", round(
        f1_score(y_test, predictions, zero_division=0), 4
    ))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    return predictions
