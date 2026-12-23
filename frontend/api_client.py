
import sys
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit

import joblib


# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]

import os

print("CURRENT DIRECTORY:", os.getcwd())
print("PROJECT ROOT:", PROJECT_ROOT)
print("ROOT EXISTS:", PROJECT_ROOT.exists())
print("ML ENGINE EXISTS:", (PROJECT_ROOT / "ml_engine").exists())
print("ML INIT EXISTS:", (PROJECT_ROOT / "ml_engine" / "__init__.py").exists())
print("PYTHON PATH:", sys.path)

# Make ml_engine accessible to Python
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import the exact feature extractor module used by the model
from ml_engine.feature_engineering.url_features import URLFeatureExtractor


# Production model path
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"


@lru_cache(maxsize=1)
def load_model():
    """Load the production model once."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Production model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def check_api_health():
    """Check model availability."""

    try:
        model = load_model()

        return {
            "status": "healthy",
            "application": "Link Guardian",
            "model_loaded": model is not None
        }

    except Exception as error:
        print("MODEL LOADING ERROR:", repr(error))

        return {
            "status": "unhealthy",
            "application": "Link Guardian",
            "model_loaded": False,
            "error": str(error)
        }


def validate_url(url):

    url = str(url).strip()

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
            raise ValueError(
                "Please provide a valid website URL."
            )

    except ValueError:
        raise ValueError(
            "Please provide a valid website URL."
        )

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
        print("URL Scan Error:", repr(error))

        return {
            "error": str(error)
        }
