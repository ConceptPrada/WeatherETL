import json
import requests
import requests_cache
from retry_requests import retry
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")  # Note: matches DB_PASSWORD in your .env
# Setup cache + retry (same as before, just applied to a plain requests session)
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)

url = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": "40.7608,40.7128",
    "longitude": "-111.8911,-74.0060",
    "hourly": ["temperature_2m", "relative_humidity_2m", "dew_point_2m", "precipitation",
               "precipitation_probability", "surface_pressure", "wind_speed_10m",
               "wind_direction_10m", "temperature_80m", "soil_temperature_0cm",
               "soil_moisture_0_to_1cm", "uv_index", "is_day", "sunshine_duration",
               "freezing_level_height", "rain", "snowfall", "showers", "snow_depth", "visibility"],
    "current": ["temperature_2m", "relative_humidity_2m", "apparent_temperature",
                "is_day", "precipitation", "rain", "showers", "weather_code",
                "snowfall", "cloud_cover", "pressure_msl", "surface_pressure",
                "wind_gusts_10m", "wind_direction_10m", "wind_speed_10m"],
    "minutely_15": ["temperature_2m", "relative_humidity_2m", "dew_point_2m",
                    "precipitation", "apparent_temperature", "direct_radiation",
                    "snowfall_height", "snowfall", "rain", "wind_speed_10m",
                    "wind_direction_10m", "wind_gusts_10m", "is_day"],
    "past_days": 1,
    "forecast_days": 1,
    "wind_speed_unit": "mph",
    "timezone": "GMT",
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
    "forecast_hours": 1,
    "past_hours": 1,
    "forecast_minutely_15": 4,
    "past_minutely_15": 4,
}

# requests handles list params (repeated keys) and comma-separated strings
# just fine here — Open-Meteo accepts both forms.
response = retry_session.get(url, params=params, timeout=30)
response.raise_for_status()

raw = response.json()

# Open-Meteo returns a LIST when multiple locations are requested.
# Always a list — even for one location — when lat/lon are comma-separated.
if isinstance(raw, dict):
    raw = [raw]

for idx, payload in enumerate(raw):
    city = "SLC" if idx == 0 else "NYC"
    print(f"LOCATION {idx + 1} ({city})")
    print(f"  keys: {list(payload.keys())}")
    print(f"  latitude:  {payload.get('latitude')}")
    print(f"  longitude: {payload.get('longitude')}")
    print(f"  timezone:  {payload.get('timezone')}")


    # TODO: PUT DATABASE INJECTION INTO HERE ALONG WITH 
    # Persist raw JSON to disk (this is your "landing zone")
    with open(f"raw_{city.lower()}.json", "w") as f:
        json.dump(payload, f, indent=2)


    print(f"  wrote raw_{city.lower()}.json ({len(json.dumps(payload))} bytes)")