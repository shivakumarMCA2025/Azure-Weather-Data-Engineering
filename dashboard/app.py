import glob
import os

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Azure Weather Analytics", layout="wide")
st.title("Azure Weather Analytics Dashboard")
st.caption("Weather API → ADLS Gen2 → Synapse Analytics → Streamlit")

def load_local():
    files = sorted(glob.glob("data/silver/weather_clean_*.csv"))
    if not files:
        return pd.DataFrame()
    return pd.read_csv(files[-1], parse_dates=["observation_time"])

def load_cloud():
    import pyodbc
    from src.load_synapse import get_connection
    conn = get_connection()
    try:
        table = os.getenv("SYNAPSE_TABLE", "dbo.WeatherHourly")
        return pd.read_sql(
            f"SELECT * FROM {table} WHERE location_name = ?",
            conn, params=[os.getenv("LOCATION_NAME", "Bengaluru")]
        )
    finally:
        conn.close()

try:
    if os.getenv("LOCAL_MODE", "true").lower() == "true":
        df = load_local()
    else:
        df = load_cloud()
except Exception as exc:
    st.error(f"Could not load data: {exc}")
    st.stop()

if df.empty:
    st.info("No data found. Run `python -m src.pipeline` first.")
    st.stop()

df["observation_time"] = pd.to_datetime(df["observation_time"])
c1, c2, c3 = st.columns(3)
c1.metric("Average temperature", f"{df['temperature_c'].mean():.1f} °C")
c2.metric("Average humidity", f"{df['humidity_pct'].mean():.0f}%")
c3.metric("Total precipitation", f"{df['precipitation_mm'].sum():.1f} mm")

st.subheader("Temperature over time")
fig = px.line(df.sort_values("observation_time"), x="observation_time",
              y="temperature_c", title="Hourly temperature (°C)")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Humidity over time")
fig2 = px.line(df.sort_values("observation_time"), x="observation_time",
               y="humidity_pct", title="Relative humidity (%)")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Weather data")
st.dataframe(df, use_container_width=True)
