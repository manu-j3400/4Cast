import sys
from geocoding import TargetFileGeocoder, TargetAPIGeocoder, ReverseFileGeocoder, ReverseAPIGeocoder
from weather import WeatherFileFetcher, WeatherAPIFetcher
from utils import f_to_c, c_to_f, feels_like

def parse_input():
    """Read and parse commands from standard input until NO MORE QUERIES."""
    commands = []
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        commands.append(line)
        if line == "NO MORE QUERIES":
            break
    try:
        # Optionally grab a REVERSE line after NO MORE QUERIES
        line = sys.stdin.readline()
        if line:
            line = line.strip()
            if line and line.startswith("REVERSE"):
                commands.append(line)
    except Exception:
        pass
    return commands

def print_failed(source, reason):
    print("FAILED")
    print(source)
    print(reason)

def main():
    commands = parse_input()
    target_geocoder = weather_fetcher = reverse_geocoder = None
    queries = []
    attribs_used = set()

    # Robust and readable input parsing for FILE/API modes
    for line in commands:
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0]
        if cmd == "TARGET":
            if parts[1] == "FILE":
                target_geocoder = TargetFileGeocoder(parts[2])
            elif parts[1] == "NOMINATIM":
                location_query = ' '.join(parts[2:]).strip()
                target_geocoder = TargetAPIGeocoder(location_query)
                attribs_used.add("FWD")
        elif cmd == "WEATHER":
            if parts[1] == "FILE":
                weather_fetcher = WeatherFileFetcher(parts[2])
            elif parts[1] == "NWS":
                weather_fetcher = WeatherAPIFetcher()
                attribs_used.add("NWS")
        elif cmd == "REVERSE":
            if parts[1] == "FILE":
                reverse_geocoder = ReverseFileGeocoder(parts[2])
            elif parts[1] == "NOMINATIM":
                reverse_geocoder = ReverseAPIGeocoder()
                attribs_used.add("REV")
        # All other lines are queries to run after setup
        elif not (cmd == "TARGET" or cmd == "WEATHER" or line == "NO MORE QUERIES"):
            queries.append(line)

    # Run each component in sequence, stop and print on errors
    try:
        lat, lon = target_geocoder.get_location()
        print(f"TARGET {lat}/N {lon}/W")
    except FileNotFoundError as e:
        print_failed(e.args[0], "MISSING")
        return
    except Exception as e:
        print_failed(str(e).split()[0], "FORMAT")
        return

    try:
        forecast_data = weather_fetcher.get_hourly_forecast(lat, lon)
        if not forecast_data or len(forecast_data) == 0:
            raise Exception("FORMAT")
        f_lat, f_lon = forecast_data[0]['lat'], forecast_data[0]['lon']
        print(f"FORECAST {f_lat}/N {f_lon}/W")
    except FileNotFoundError as e:
        print_failed(e.args[0], "MISSING")
        return
    except Exception as e:
        reason = "FORMAT" if "FORMAT" in str(e) else "NETWORK"
        print_failed(str(e).split()[0], reason)
        return

    try:
        desc = reverse_geocoder.get_description(f_lat, f_lon)
        print(desc)
    except FileNotFoundError as e:
        print_failed(e.args[0], "MISSING")
        return
    except Exception as e:
        print_failed(str(e).split()[0], "FORMAT" if "FORMAT" in str(e) else "NETWORK")
        return

    # Weather/stat queries
    for query in queries:
        parts = query.split()
        if parts[0:2] == ["TEMPERATURE", "AIR"]:
            scale, length, which = parts[2:]
            length = int(length)
            field = 'temp_f' if scale == 'F' else 'temp_c'
            values = [hour[field] for hour in forecast_data[:length]]
            res_val = max(values) if which == "MAX" else min(values)
            dt = forecast_data[values.index(res_val)]['datetime']
            print(f"{dt} {res_val:.4f}")
        elif parts[0:2] == ["TEMPERATURE", "FEELS"]:
            scale, length, which = parts[2:]
            length = int(length)
            values = []
            for hour in forecast_data[:length]:
                temp = hour['temp_f']
                humidity = hour['humidity']
                wind = hour['wind']
                feels = feels_like(temp, humidity, wind)
                if scale == 'C':
                    feels = f_to_c(feels)
                values.append(feels)
            res_val = max(values) if which == "MAX" else min(values)
            dt = forecast_data[values.index(res_val)]['datetime']
            print(f"{dt} {res_val:.4f}")
        elif parts[0] == "HUMIDITY":
            length, which = int(parts[1]), parts[2]
            values = [hour['humidity'] for hour in forecast_data[:length]]
            res_val = max(values) if which == "MAX" else min(values)
            dt = forecast_data[values.index(res_val)]['datetime']
            print(f"{dt} {res_val:.4f}%")
        elif parts[0] == "WIND":
            length, which = int(parts[1]), parts[2]
            values = [hour['wind'] for hour in forecast_data[:length]]
            res_val = max(values) if which == "MAX" else min(values)
            dt = forecast_data[values.index(res_val)]['datetime']
            print(f"{dt} {res_val:.4f}")
        elif parts[0] == "PRECIPITATION":
            length, which = int(parts[1]), parts[2]
            values = [hour.get('precipitation', 0) for hour in forecast_data[:length]]
            res_val = max(values) if which == "MAX" else min(values)
            dt = forecast_data[values.index(res_val)]['datetime']
            print(f"{dt} {res_val:.4f}%")

    # Attribution messages (required per project spec)
    if attribs_used:
        if "FWD" in attribs_used:
            print("**Forward geocoding data from OpenStreetMap")
        if "REV" in attribs_used:
            print("**Reverse geocoding data from OpenStreetMap")
        if "NWS" in attribs_used:
            print("**Real-time weather data from National Weather Service, United States Department of Commerce")

if __name__ == "__main__":
    main()
