
import requests

API_URL = "http://127.0.0.1:8000"


def check_api_health():

    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") == "healthy" and data.get("model_loaded"):
            return data

        return None

    except requests.RequestException as error:
        print("API Health Error:", error)
        return None


def scan_url(url):

    try:
        response = requests.post(
            f"{API_URL}/predict",
            json={"url": url},
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        print("URL Scan Error:", error)

        return {
            "error": str(error)
        }
