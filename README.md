# 🛡️ Link Guardian

**AI-Based Phishing URL Detection System**

[![Live Demo](https://img.shields.io/badge/Live_Demo-Link_Guardian-FF4B4B?logo=streamlit&logoColor=white)](https://linkguardian.streamlit.app/)

Link Guardian is a machine learning web application that analyzes URL
characteristics to classify URLs as phishing or legitimate. It provides
an interactive interface for scanning URLs, viewing prediction scores,
and reviewing scan history and analytics.

## Live Demo

[Open Link Guardian](https://linkguardian.streamlit.app/)

## Features

- **URL Scanner:** Analyze a URL and display its predicted class.
- **Model Confidence:** Show the model's prediction score.
- **Risk Level:** Display an estimated risk level based on the prediction.
- **Dashboard:** Access the scanner, analytics, and scan history.
- **Analytics and Scan History:** Review scan results and summary information.
- **FastAPI REST API:** Run the backend locally for API-based inference.
- **Streamlit Deployment:** Use the live app without installing Python.

The live Streamlit app loads the trained model directly. The FastAPI
backend is also available for local API use.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Scikit-learn | Machine learning pipeline and Random Forest |
| Pandas and NumPy | Data processing |
| Streamlit | Web interface and dashboard |
| Plotly | Interactive visualizations |
| FastAPI | REST API |
| Joblib | Model serialization and loading |
| Streamlit Community Cloud | Live deployment |

## Dataset

The project uses the
[PhiUSIIL Phishing URL Dataset](https://archive.ics.uci.edu/dataset/967/phiusil+phishing+url+dataset)
from the UCI Machine Learning Repository.

The model uses 17 URL-based features, including URL length, domain
length, subdomain count, character ratios, and HTTPS usage.

## How It Works

1. The user enters a URL in the Streamlit interface.
2. The application validates and normalizes the URL.
3. The feature extractor converts the URL into numerical features.
4. The trained Random Forest pipeline predicts phishing or legitimate.
5. The interface displays the prediction, model score, and estimated risk.

## Project Structure

```text
LinkGuardian/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI routes and inference
│   └── schemas.py              # API data schemas
├── frontend/
│   ├── __init__.py
│   ├── app.py                  # Streamlit interface
│   └── api_client.py           # URL validation and model inference
├── ml_engine/
│   ├── __init__.py
│   ├── data_engineering/
│   │   ├── __init__.py
│   │   ├── data_loader.py      # Dataset loading
│   │   ├── eda.py              # Exploratory data analysis
│   │   └── preprocessing.py    # Data cleaning and preparation
│   ├── feature_engineering/
│   │   ├── __init__.py
│   │   ├── feature_selection.py
│   │   └── url_features.py     # URL feature extraction
│   └── model_development/
│       ├── __init__.py
│       ├── compare_models.py    # Model comparison
│       ├── evaluation.py        # Evaluation metrics
│       ├── model_saver.py       # Model persistence
│       ├── test_candidate.py    # Candidate model testing
│       ├── test_github_similarity.py
│       ├── test_prediction.py   # Prediction testing
│       └── train_model.py       # Model training
├── models/
│   └── best_model.joblib       # Trained production pipeline
├── data/                       # Dataset workspace
├── reports/                    # Evaluation reports
├── test_feature_extraction.py  # Feature extraction tests
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

## Team Contributions

| Member | Role | Responsibilities |
|---|---|---|
| Member 1 | Data Engineering | Dataset loading, cleaning, preprocessing, and exploratory analysis |
| Member 2 | Feature Engineering | URL feature extraction, feature selection, and feature testing |
| Member 3 | Model Development | Random Forest training, model comparison, evaluation, and saving the pipeline |
| Member 4 | Backend Development | FastAPI routes, request validation, model loading, and prediction endpoints |
| Member 5 | Frontend and Deployment | Streamlit interface, analytics, scan history, deployment, and integration |

## About the Developer

I am a BS Artificial Intelligence student with a strong interest in
machine learning, software development, and AI-powered robotics.
Through Link Guardian, I explored how a trained ML pipeline can be
integrated into a usable web application, from URL feature extraction
to deployment.

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/adeelsyed5486115-ux/LinkGuardian.git
cd LinkGuardian
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start the Streamlit app

Run from the project root:

```bash
streamlit run frontend/app.py
```

The Streamlit app loads `models/best_model.joblib` directly. You do not
need to start FastAPI for the current Streamlit scanner.

### 5. Run the FastAPI backend (optional)

To use the REST API, open another terminal, activate the same virtual
environment, and run:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open the interactive API documentation at
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Disclaimer

This project is for educational purposes. Predictions and model scores
do not guarantee website safety. A legitimate URL may be flagged, and
a phishing URL may be missed. Do not enter sensitive information on
unfamiliar websites.