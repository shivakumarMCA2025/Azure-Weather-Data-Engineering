import json
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

def transform_raw(raw_path, run_time):
    payload = json.loads(Path(raw_path).read_text(encoding="utf-8"))
    hourly = payload["hourly"]
    df = pd.DataFrame({
        "observation_time": pd.to_datetime(hourly["time"]),
        "temperature_c": hourly["temperature_2m"],
        "humidity_pct": hourly["relative_humidity_2m"],
        "precipitation_mm": hourly["precipitation"],
        "wind_speed_kmh": hourly["wind_speed_10m"],
        "weather_code": hourly["weather_code"],
    })
    df["location_name"] = os.getenv("LOCATION_NAME", "Bengaluru")
    df["ingestion_run"] = run_time

    # Basic quality checks and cleaning
    df = df.drop_duplicates(subset=["observation_time", "location_name"])
    numeric = [
        "temperature_c", "humidity_pct", "precipitation_mm",
        "wind_speed_kmh", "weather_code"
    ]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["observation_time", "temperature_c"])
    df = df[df["humidity_pct"].between(0, 100)]
    df = df[df["precipitation_mm"] >= 0]
    return df

def save_silver(df, run_time):
    path = Path("data/silver") / f"weather_clean_{run_time}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path

def upload_silver_to_adls(local_path, run_time):
    from azure.storage.blob import BlobServiceClient

    account = os.environ["AZURE_STORAGE_ACCOUNT"]
    key = os.environ["AZURE_STORAGE_KEY"]
    container = os.getenv("SILVER_CONTAINER", "silver")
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
