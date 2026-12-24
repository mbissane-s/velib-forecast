"""Save one snapshot of every Vélib' station, with the current weather in Paris."""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

VELIB_URL = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
DATA_DIR = Path(__file__).parent / "data"


def get_json(url, params=None):
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def get_status():
    stations = get_json(f"{VELIB_URL}/station_status.json")["data"]["stations"]
    rows = []
    for s in stations:
        # the API gives [{"mechanical": 8}, {"ebike": 0}]
        bikes = {}
        for bike_type in s["num_bikes_available_types"]:
            bikes.update(bike_type)
        rows.append({
            "station_id": s["station_id"],
            "mechanical": bikes.get("mechanical", 0),
            "ebike": bikes.get("ebike", 0),
            "docks": s["num_docks_available"],
            "is_renting": s["is_renting"],
            "is_returning": s["is_returning"],
            "last_reported": s["last_reported"],
        })
    return pd.DataFrame(rows)


def get_stations():
    stations = get_json(f"{VELIB_URL}/station_information.json")["data"]["stations"]
    columns = ["station_id", "name", "lat", "lon", "capacity"]
    return pd.DataFrame(stations)[columns].sort_values("station_id")


def get_weather():
    params = {
        "latitude": 48.8566,
        "longitude": 2.3522,
        "current": "temperature_2m,precipitation,wind_speed_10m",
    }
    return get_json(WEATHER_URL, params)["current"]


def main():
    now = datetime.now(timezone.utc).replace(microsecond=0)

    snapshot = get_status()
    snapshot.insert(0, "collected_at", now)

    # a missing weather value is better than a missing snapshot
    try:
        weather = get_weather()
    except requests.RequestException as error:
        print("No weather this time:", error)
        weather = {}
    snapshot["temperature"] = weather.get("temperature_2m", float("nan"))
    snapshot["precipitation"] = weather.get("precipitation", float("nan"))
    snapshot["wind_speed"] = weather.get("wind_speed_10m", float("nan"))

    # one small file per snapshot, so git never has to rewrite a big one
    folder = DATA_DIR / "snapshots" / now.strftime("%Y-%m-%d")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{now:%H%M%S}.parquet"
    snapshot.to_parquet(path, index=False)
    print(f"{len(snapshot)} stations saved to {path.relative_to(DATA_DIR.parent)}")

    get_stations().to_csv(DATA_DIR / "stations.csv", index=False)


if __name__ == "__main__":
    main()
