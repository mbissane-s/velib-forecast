# Vélib' forecast

Will there still be a bike (or a free dock) at this Vélib' station in 30 minutes?

Work in progress: the project is currently collecting data.

## Data

`collect.py` saves the state of every station and the current weather in Paris. GitHub Actions is scheduled to run it every 15 minutes and commits the result to `data/`:

- `data/snapshots/<day>/<time>.parquet`: bikes and free docks per station, plus temperature, rain and wind. Times are in UTC.
- `data/stations.csv`: name, position and capacity of each station.

## Run it

```
pip install -r requirements.txt
python collect.py
```

## Credits

- Stations: [Vélib' Métropole open data](https://www.velib-metropole.fr/donnees-open-data-gbfs-du-service-velib-metropole)
- Weather: [Open-Meteo](https://open-meteo.com/)
