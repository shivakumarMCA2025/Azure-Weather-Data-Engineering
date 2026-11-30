import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.open-meteo.com/v1/forecast"

def fetch_weather():
    params = {
        "latitude": float(os.getenv("LATITUDE", "12.9716")),
        "longitude": float(os.getenv("LONGITUDE", "77.5946")),
        "hourly": (
            "temperature_2m,relative_humidity_2m,precipitation,"
            "wind_speed_10m,weather_code"
        ),
        "forecast_days": 3,
        "timezone": "Asia/Kolkata",
    }
    response = requests.get(BASE_URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()

def save_raw(payload):
    run_time = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    local_path = Path("data/bronze") / f"weather_{run_time}.json"
    local_path.parent.mkdir(parents=True, exist_ok=True)
    local_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return local_path, run_time

def upload_raw_to_adls(local_path, run_time):
    from azure.storage.blob import BlobServiceClient

    account = os.environ["AZURE_STORAGE_ACCOUNT"]
    key = os.environ["AZURE_STORAGE_KEY"]
    container = os.getenv("BRONZE_CONTAINER", "bronze")
    service = BlobServiceClient(
        account_url=f"https://{account}.blob.core.windows.net",
        credential=key,
    )
    blob_name = f"weather/year={run_time[:4]}/month={run_time[4:6]}/{local_path.name}"
    with open(local_path, "rb") as data:
        service.get_blob_client(container=container, blob=blob_name).upload_blob(
            data, overwrite=True
        )
    return blob_name
