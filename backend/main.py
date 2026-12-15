
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.joblib"

app = FastAPI(
    title="Link Guardian API",
    description="AI-Based Phishing URL Detection API",
    version="1.0.0"
)

try:
    model = joblib.load(MODEL_PATH)
    print("ML Model loaded successfully!")
except Exception as error:
    model = None
    print(f"Model loading failed: {error}")

class URLRequest(BaseModel):

    url: str

    @field_validator("url")
    @classmethod
    def validate_url(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("URL cannot be empty.")

        if not value.startswith(("http://", "https://")):
            value = "https://" + value

        if len(value) > 2048:
            raise ValueError("URL is too long.")

        from urllib.parse import urlsplit

        try:
            parsed = urlsplit(value)

            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or "." not in parsed.hostname
            ):
                raise ValueError("Please provide a valid website URL.")

        except ValueError:
            raise ValueError("Please provide a valid website URL.")

        return value

class PredictionResponse(BaseModel):

    url: str
    prediction: str
    confidence: float = Field(ge=0, le=1)
    risk_level: str

@app.get("/")
def home():

    return {
        "message": "Welcome to Link Guardian API",
        "status": "running"
    }

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Link Guardian",
        "model_loaded": model is not None
    }

@app.post("/predict", response_model=PredictionResponse)
def predict_url(request: URLRequest):

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="ML model is not available."
        )

    url = request.url

    try:

        prediction = int(model.predict([url])[0])

        probabilities = model.predict_proba([url])[0]

        confidence = float(max(probabilities))

        if prediction == 0:
            result = "Phishing"
            risk_level = "High"
        else:
            result = "Legitimate"
            risk_level = "Low"

        return PredictionResponse(
            url=url,
            prediction=result,
            confidence=round(confidence, 4),
            risk_level=risk_level
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )