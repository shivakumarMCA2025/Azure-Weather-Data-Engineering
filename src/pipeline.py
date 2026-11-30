import os
from dotenv import load_dotenv

from src.ingest import fetch_weather, save_raw, upload_raw_to_adls
from src.transform import transform_raw, save_silver, upload_silver_to_adls

load_dotenv()

def main():
    local_mode = os.getenv("LOCAL_MODE", "true").lower() == "true"
    print("1/4 Fetching API data...")
    payload = fetch_weather()

    print("2/4 Saving raw JSON...")
    raw_path, run_time = save_raw(payload)
    if not local_mode:
        upload_raw_to_adls(raw_path, run_time)

    print("3/4 Transforming data...")
    df = transform_raw(raw_path, run_time)
    silver_path = save_silver(df, run_time)
    if not local_mode:
        upload_silver_to_adls(silver_path, run_time)

    print(f"Transformed {len(df)} rows -> {silver_path}")

    if not local_mode:
        print("4/4 Loading into Synapse...")
        from src.load_synapse import load_dataframe
        load_dataframe(df)
        print("Synapse load completed.")
    else:
        print("Local mode: skipped Azure upload and Synapse load.")
        print("Set LOCAL_MODE=false after configuring Azure resources.")

if __name__ == "__main__":
    main()
