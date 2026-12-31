# Vélib' forecast

Will there still be a bike (or a free dock) at this Vélib' station in 30 minutes?

Work in progress: the project is currently collecting data.

## Data

`collect.py` saves the state of every station and the current weather in Paris. GitHub Actions runs it every 15 minutes and commits the result to `data/`:

- `data/snapshots/<day>/<time>.parquet`: bikes and free docks per station, plus temperature, rain and wind. Times are in UTC.
- `data/stations.csv`: name, position and capacity of each station.

GitHub's own scheduler turned out to be unreliable (3 to 5 runs a day instead of 96), so since December 30, 2026 a small Google Apps Script triggers the workflow. The few snapshots taken before that are hours apart.

## Run it

```
pip install -r requirements.txt
python collect.py
```

## Credits

- Stations: [Vélib' Métropole open data](https://www.velib-metropole.fr/donnees-open-data-gbfs-du-service-velib-metropole)
- Weather: [Open-Meteo](https://open-meteo.com/)
