
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


# Load project environment variables
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


class RealtimeManager:

    def __init__(self):
        self.api_url = API_URL
        self.timeout = 10

    def get_metrics(self):
        """Fetch real-time business metrics from FastAPI."""

        try:
            response = requests.get(
                f"{self.api_url}/metrics",
                timeout=self.timeout
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Could not fetch real-time metrics: {exc}"
            ) from exc

    def get_latest_transactions(self, limit=20):
        """Fetch the latest transactions from FastAPI."""

        try:
            response = requests.get(
                f"{self.api_url}/transactions/latest",
                params={"limit": limit},
                timeout=self.timeout
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Could not fetch latest transactions: {exc}"
            ) from exc

    def test_connection(self):
        """Check whether the FastAPI server is reachable."""

        try:
            response = requests.get(
                f"{self.api_url}/",
                timeout=self.timeout
            )

            response.raise_for_status()
            return True

        except requests.RequestException:
            return False
