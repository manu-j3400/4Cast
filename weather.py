# weather.py

import json
from utils import f_to_c

class WeatherFileFetcher:
    def __init__(self, filename):
        self.filename = filename
    def get_hourly_forecast(self, lat, lon):
        with open(self.filename) as f:
            data = json.load(f)
        # Try various locations for periods!
        periods = None
        # GeoJSON style, periods inside properties
        if 'properties' in data and 'periods' in data['properties']:
            periods = data['properties']['periods']
        # If it's just a list at the top level
        elif isinstance(data, list):
            periods = data
        # If it's under 'hourly'
        elif 'hourly' in data:
            periods = data['hourly']
        else:
            raise Exception(self.filename + ' FORMAT')
        # Map periods into a list of dicts with the right keys
        result = []
        for p in periods:
            # handle keys for temperature/humidity/wind etc.
            wind_val = p.get('windSpeed', '0').split()[0]
            humidity = (p.get('relativeHumidity', {}).get('value', 0)
                        if isinstance(p.get('relativeHumidity'), dict)
                        else p.get('relativeHumidity', 0))
            precipitation = (p.get('probabilityOfPrecipitation', {}).get('value', 0)
                             if isinstance(p.get('probabilityOfPrecipitation'), dict)
                             else p.get('probabilityOfPrecipitation', 0))
            temp_f = p.get('temperature')
            temp_c = f_to_c(temp_f) if temp_f is not None else None
            obj = {
                'datetime': p.get('startTime'),
                'temp_f': temp_f,
                'temp_c': temp_c,
                'humidity': humidity,
                'wind': float(wind_val) if wind_val else 0,
                'precipitation': precipitation,
                'lat': lat, 'lon': lon,
            }
            result.append(obj)
        return result


class WeatherAPIFetcher:
    def get_hourly_forecast(self, lat, lon):
        import urllib.request, json
        url = f"https://api.weather.gov/points/{lat},{lon}"
        headers = {
            "User-Agent": "(https://www.ics.uci.edu/~thornton/icsh32/ProjectGuide/Project3)"
        }
        req = urllib.request.Request(url, headers=headers)
        try:
            resp = urllib.request.urlopen(req)
            if resp.getcode() != 200:
                raise Exception(url + " NOT 200")
            point_data = json.load(resp)
            forecast_url = point_data['properties']['forecastHourly']
        except Exception:
            raise Exception(url + " NETWORK")
        # Second API call
        req2 = urllib.request.Request(forecast_url, headers=headers)
        try:
            resp2 = urllib.request.urlopen(req2)
            if resp2.getcode() != 200:
                raise Exception(forecast_url + " NOT 200")
            forecast_data = json.load(resp2)
            periods = forecast_data['properties']['periods']
            result = []
            for p in periods:
                wind_val = p['windSpeed'].split()[0] if 'windSpeed' in p and p['windSpeed'] else 0
                obj = {
                    'datetime': p['startTime'],
                    'temp_f': p['temperature'],
                    'temp_c': f_to_c(p['temperature']),
                    'humidity': p.get('relativeHumidity', {}).get('value', 0),
                    'wind': float(wind_val),
                    'lat': lat,
                    'lon': lon,
                    # Add precipitation if present
                    'precipitation': p.get('probabilityOfPrecipitation', {}).get('value', 0),
                }
                result.append(obj)
            return result
        except Exception:
            raise Exception(forecast_url + " NETWORK")
