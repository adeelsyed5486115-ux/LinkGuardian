
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit

import joblib


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"


@lru_cache(maxsize=1)
def load_model():
    """Load the production ML model once."""
    return joblib.load(MODEL_PATH)


def check_api_health():
    """Check whether the ML model is available."""

    try:
        model = load_model()

        if model is not None:
            return {
                "status": "healthy",
                "application": "Link Guardian",
                "model_loaded": True
            }

        return None

    except Exception as error:
        print("Model Loading Error:", error)
        return None


def validate_url(url):
    """Apply the same URL validation as the FastAPI backend."""

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    if len(url) > 2048:
        raise ValueError("URL is too long.")

    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or "." not in parsed.hostname
        ):
            raise ValueError("Please provide a valid website URL.")

    except ValueError:
        raise ValueError("Please provide a valid website URL.")

    return url


def scan_url(url):
    """Predict whether a URL is phishing or legitimate."""

    try:
        model = load_model()

        url = validate_url(url)

        prediction = int(model.predict([url])[0])

        probabilities = model.predict_proba([url])[0]

        confidence = float(max(probabilities))

        if prediction == 0:
            result = "Phishing"
            risk_level = "High"
        else:
            result = "Legitimate"
            risk_level = "Low"

        return {
            "url": url,
            "prediction": result,
            "confidence": round(confidence, 4),
            "risk_level": risk_level
        }

    except Exception as error:
        print("URL Scan Error:", error)

        return {
            "error": str(error)
        }
