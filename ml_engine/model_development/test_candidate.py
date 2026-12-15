
import sys
from pathlib import Path
import joblib

# Project root ko Python import path mein add karo.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

MODEL_PATH = PROJECT_ROOT / "models" / "best_model_candidate.joblib"

print("\nLINK GUARDIAN - CANDIDATE MODEL TEST")
print("=" * 60)

# Model load karo.
model = joblib.load(MODEL_PATH)

urls = [
    "https://www.google.com",
    "https://www.wikipedia.org",
    "https://www.microsoft.com",
    "https://www.amazon.com",
    "https://github.com",
    "https://www.youtube.com",
]

# Pipeline ko raw URLs pass karo.
predictions = model.predict(urls)
probabilities = model.predict_proba(urls)

for url, prediction, probability in zip(
    urls, predictions, probabilities
):
    result = "Phishing" if prediction == 0 else "Legitimate"

    print(f"\nURL: {url}")
    print(f"Prediction: {result}")
    print(f"Phishing probability: {probability[0] * 100:.2f}%")
    print(f"Legitimate probability: {probability[1] * 100:.2f}%")

print("\n" + "=" * 60)
print("TEST COMPLETED")
