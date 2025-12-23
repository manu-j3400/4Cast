#  4Cast

This project is a command‑line Python application that answers weather‑related questions such as “What is the hottest it will feel near a given location over the next N hours?” by combining geocoding and hourly forecast data.[1]

## Features

- Forward geocoding of human‑readable locations (e.g., “Bren Hall, Irvine, CA”) to latitude/longitude using Nominatim / OpenStreetMap data.
- Reverse geocoding of forecast points back into human‑readable addresses.
- Retrieval of hourly weather forecasts from the National Weather Service in GeoJSON format.
- Computation of:
  - Air temperature (min/max over a time window, in °F or °C).
  - “Feels like” temperature using heat index and wind chill formulas.
  - Humidity, wind speed, and precipitation (min/max over a time window).
- Ability to read all required data either from live web APIs or from local JSON files for deterministic testing.
- Graceful failure reporting when API or file access fails (network error, non‑200 status, missing file, bad format).

## Input Format and Usage

The program is driven entirely by lines of input on stdin; it does not prompt the user.

Core commands the program understands:

- `TARGET NOMINATIM <description>`  
  - Forward‑geocode a human‑readable place description using Nominatim to get the target latitude/longitude.
- `TARGET FILE <path>`  
  - Load previously saved forward‑geocoding results from a local file.
- `WEATHER NWS`  
  - Fetch hourly forecast data near the target location from the NWS API (GeoJSON).
- `WEATHER FILE <path>`  
  - Load hourly forecast data from a local JSON file.
- Query lines (zero or more), in any order:
  - `TEMPERATURE AIR <F|C> <hours> <MAX|MIN>`  
  - `TEMPERATURE FEELS <F|C> <hours> <MAX|MIN>`  
  - `HUMIDITY <hours> <MAX|MIN>`  
  - `WIND <hours> <MAX|MIN>`  
  - `PRECIPITATION <hours> <MAX|MIN>` 
- `NO MORE QUERIES`  
  - Marks the end of the query section.
- Reverse‑geocoding source:
  - `REVERSE NOMINATIM`  
  - `REVERSE FILE <path>`

Example session:

```text
TARGET NOMINATIM Bren Hall, Irvine, CA
WEATHER NWS
TEMPERATURE AIR F 12 MAX
HUMIDITY 24 MIN
NO MORE QUERIES
REVERSE NOMINATIM
```

The program prints:

- A `TARGET` line with the resolved latitude/longitude.  
- A `FORECAST` line with the forecast point latitude/longitude.  
- A human‑readable description of the forecast location (reverse geocoding).  
- One line per query with the timestamp and the computed value.

## Installation and Running

- Python version: Use the course‑specified Python 3.x version (same as for ICS H32 projects).[2]
- No third‑party libraries are used; only the Python standard library (e.g., `urllib`, `json`, `datetime`, `time`).

To run:

```bash
python main.py < input.txt
```

Where `input.txt` contains the commands described above.

If you want to test with the instructor’s sample data:

```bash
python main.py < sample_input.txt
```

Where `sample_input.txt` references `nominatim_target.json`, `nws_hourly.json`, and `nominatim_reverse.json` downloaded from the project page.
