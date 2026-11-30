import os
import pandas as pd
import pyodbc
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    server = os.environ["SYNAPSE_SERVER"]
    database = os.environ["SYNAPSE_DATABASE"]
    user = os.environ["SYNAPSE_USER"]
    password = os.environ["SYNAPSE_PASSWORD"]
    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER=tcp:{server},1433;"
        f"DATABASE={database};UID={user};PWD={password};"
        "Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"
    )
    return pyodbc.connect(connection_string)

def load_dataframe(df: pd.DataFrame):
    table = os.getenv("SYNAPSE_TABLE", "dbo.WeatherHourly")
    columns = [
        "observation_time", "location_name", "temperature_c", "humidity_pct",
        "precipitation_mm", "wind_speed_kmh", "weather_code", "ingestion_run"
    ]
    data = df[columns].copy()
    data["observation_time"] = data["observation_time"].dt.to_pydatetime()

    placeholders = ",".join(["?"] * len(columns))
    col_sql = ",".join(f"[{c}]" for c in columns)
    sql = f"INSERT INTO {table} ({col_sql}) VALUES ({placeholders})"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.fast_executemany = True
        cursor.executemany(sql, data.itertuples(index=False, name=None))
        conn.commit()
    finally:
        conn.close()
