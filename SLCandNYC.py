import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry

# --- Make pandas print FULL DataFrames (no "..." truncation) ---
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)
pd.set_option("display.max_colwidth", None)

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

url = "https://api.open-meteo.com/v1/forecast"

# Multiple locations: Salt Lake City + two NYC points
# Coordinates are passed as comma-separated strings
params = {
    "latitude": "40.7608,40.7128",   # SLC, Manhattan, Brooklyn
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
    "temperature_unit": "fahrenheit",
    "precipitation_unit": "inch",
    "forecast_hours": 1,
    "past_hours": 1,
    "forecast_minutely_15": 4,
    "past_minutely_15": 4,
}

responses = openmeteo.weather_api(url, params=params)

# Multi-location: responses is an array, iterate through each location
for idx, response in enumerate(responses):
    print(f"\n{'='*80}")
    print(f"LOCATION {idx + 1}")
    print(f"{'='*80}")
    print(f"Coordinates: {abs(response.Latitude())}°{'S' if response.Latitude() < 0 else 'N'} "
          f"{abs(response.Longitude())}°{'W' if response.Longitude() < 0 else 'E'}")
    print(f"Elevation: {response.Elevation()} m asl")
    print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # ---------- Current data ----------
    current = response.Current()
    current_vars = [current.Variables(i).Value() for i in range(current.VariablesLength())]
    current_names = ["temperature_2m", "relative_humidity_2m", "apparent_temperature",
                     "is_day", "precipitation", "rain", "showers", "weather_code",
                     "snowfall", "cloud_cover", "pressure_msl", "surface_pressure",
                     "wind_gusts_10m", "wind_direction_10m", "wind_speed_10m"]

    print(f"\nCurrent time: {current.Time()}")
    for name, val in zip(current_names, current_vars):
        print(f"Current {name}: {val}")

    # ---------- Minutely 15 data ----------
    minutely_15 = response.Minutely15()
    minutely_15_names = ["temperature_2m", "relative_humidity_2m", "dew_point_2m",
                         "precipitation", "apparent_temperature", "direct_radiation",
                         "snowfall_height", "snowfall", "rain", "wind_speed_10m",
                         "wind_direction_10m", "wind_gusts_10m", "is_day"]

    minutely_15_data = {
        "date": pd.date_range(
            start=pd.to_datetime(minutely_15.Time(), unit="s", utc=True),
            end=pd.to_datetime(minutely_15.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=minutely_15.Interval()),
            inclusive="left"
        )
    }
    for i, name in enumerate(minutely_15_names):
        minutely_15_data[name] = minutely_15.Variables(i).ValuesAsNumpy()

    minutely_15_df = pd.DataFrame(data=minutely_15_data)
    print(f"\nMinutely15 data\n{minutely_15_df}")

    # ---------- Hourly data ----------
    hourly = response.Hourly()
    hourly_names = ["temperature_2m", "relative_humidity_2m", "dew_point_2m",
                    "precipitation", "precipitation_probability", "surface_pressure",
                    "wind_speed_10m", "wind_direction_10m", "temperature_80m",
                    "soil_temperature_0cm", "soil_moisture_0_to_1cm", "uv_index",
                    "is_day", "sunshine_duration", "freezing_level_height", "rain",
                    "snowfall", "showers", "snow_depth", "visibility"]

    hourly_data = {
        "date": pd.date_range(
            start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
            end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=hourly.Interval()),
            inclusive="left"
        )
    }
    for i, name in enumerate(hourly_names):
        hourly_data[name] = hourly.Variables(i).ValuesAsNumpy()

    hourly_df = pd.DataFrame(data=hourly_data)
    print(f"\nHourly data\n{hourly_df}")