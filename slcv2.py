import json
import requests_cache
from retry_requests import retry

cache_session = requests_cache.CachedSession(".cache", expire_after=900)  # 15 min
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)

CITIES = [
    {"code": "SLC", "lat": 40.7608, "lon": -111.8911},
    {"code": "NYC", "lat": 40.7128, "lon": -74.0060},
]

params = {
    "latitude": ",".join(str(c["lat"]) for c in CITIES),
    "longitude": ",".join(str(c["lon"]) for c in CITIES),
    "current": [
        "temperature_2m",
        "apparent_temperature",
        "relative_humidity_2m",
        "precipitation",
        "weather_code",
        "wind_speed_10m",
        "is_day",
    ],
    "minutely_15": [
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "rain",
        "snowfall",
        "wind_speed_10m",
        "wind_gusts_10m",
        "wind_direction_10m",
        "is_day",
    ],
    "past_minutely_15": 4,
    "forecast_minutely_15": 0,  # avoid mixing forecasts into actuals unless modeled separately
    "wind_speed_unit": "mph",
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
    "timezone": "GMT",
}

response = retry_session.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=30)
response.raise_for_status()

raw = response.json()
if isinstance(raw, dict):
    raw = [raw]

for city, payload in zip(CITIES, raw):
    code = city["code"].lower()
    out = {
        "city_code": city["code"],
        "request_params": params,
        "payload": payload,
    }
    with open(f"raw_{code}.json", "w") as f:
        json.dump(out, f, indent=2)