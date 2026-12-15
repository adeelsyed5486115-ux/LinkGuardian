# Link Guardian

AI-Based Phishing URL Detection System

A machine learning web application that detects phishing and legitimate URLs.

## Features
- URL phishing detection
- Interactive Streamlit dashboard
- FastAPI REST API
- Model analytics and scan history interface

## Technology
Python, Scikit-learn, Pandas, NumPy, FastAPI, Streamlit, Plotly.

## Dataset
PhiUSIIL Phishing URL Dataset: https://archive.ics.uci.edu/dataset/967/phiusil+phishing+url+dataset

## Run Backend
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

## Run Frontend
streamlit run frontend/app.py

## Disclaimer
Educational project. Predictions do not guarantee website safety.
