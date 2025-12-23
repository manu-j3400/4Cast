# geocoding.py

import re
import json

class TargetFileGeocoder:
    def __init__(self, filename):
        self.filename = filename
    def get_location(self):
        try:
            with open(self.filename) as f:
                data = json.load(f)
            # Adjust keys if needed!
            first = data[0]

            lat = float(first['lat'])
            lon = float(first['lon'])

            return lat, lon
        except FileNotFoundError:
            raise FileNotFoundError(self.filename)
        except Exception:
            raise Exception(self.filename + ' FORMAT')

import re

class TargetAPIGeocoder:
    def __init__(self, location):
        # Remove zero-width space/non-breaking space, etc.
        self.location = re.sub(r'[\u200B-\u200D\uFEFF]', '', location).strip()
    def get_location(self):
        import urllib.parse, urllib.request, json
        url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(self.location)}&format=jsonv2"
        headers = {
            "Referer": "https://www.ics.uci.edu/~thornton/icsh32/ProjectGuide/Project3/mjawaha1"
        }
        req = urllib.request.Request(url, headers=headers)
        try:
            resp = urllib.request.urlopen(req)
            data = json.load(resp)
            # Defensive check: make sure we have a non-empty list
            if not data or not isinstance(data, list) or len(data) == 0:
                print("Nominatim result was empty or wrong type:", data)
                raise Exception(url + " FORMAT")
            # Prefer Donald Bren Hall if it's in results
            for place in data:
                if "Donald Bren Hall" in place.get("display_name", ""):
                    lat = float(place["lat"])
                    lon = float(place["lon"])
                    return lat, lon
            # Otherwise use first result
            first = data[0]
            lat = float(first["lat"])
            lon = float(first["lon"])
            return lat, lon
        except Exception as e:
            # Optionally print the actual response/error for debugging
            print(f"Nominatim API error or bad result for query {self.location}: {e}")
            raise Exception(url + " FORMAT")


class ReverseFileGeocoder:
    def __init__(self, filename):
        self.filename = filename
    def get_description(self, lat, lon):
        try:
            with open(self.filename) as f:
                data = json.load(f)
            return data['display_name']
        except FileNotFoundError:
            raise FileNotFoundError(self.filename)
        except Exception:
            raise Exception(self.filename + ' FORMAT')

class ReverseAPIGeocoder:
    def get_description(self, lat, lon):
        import urllib.request, urllib.parse, json, time
        url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=jsonv2"
        headers = {
            "Referer": "https://www.ics.uci.edu/~thornton/icsh32/ProjectGuide/Project3/mjawaha1"
        }
        req = urllib.request.Request(url, headers=headers)
        time.sleep(1) # Respect Nominatim rate limit
        try:
            resp = urllib.request.urlopen(req)
            data = json.load(resp)
            return data['display_name']
        except Exception:
            raise Exception(url + " NETWORK")
