
import sys
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit

import joblib

# Project root ko Python path mein sabse pehle add karo
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Model path
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def check_api_health():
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
        raise ValueError("Please enter a URL.")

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
            raise ValueError("Please enter a valid URL.")

    except ValueError:
        raise ValueError("Please enter a valid URL.")

    return url


def scan_url(url):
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
        print("URL SCAN ERROR:", repr(error))
        return {"error": str(error)}
