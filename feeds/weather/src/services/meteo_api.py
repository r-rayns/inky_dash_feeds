import niquests
import openmeteo_requests
from inky_dash_common.logger import get_logger
from openmeteo_sdk.VariablesWithTime import VariablesWithTime
from src.models.weather_model import CurrentWeather

logger = get_logger("inky_weather")
meteo_url = "https://api.open-meteo.com/v1/forecast"
session = niquests.Session(
    retries=niquests.RetryConfiguration(
        total=5, backoff_factor=0.2, status_forcelist=(500, 502, 504)
    ),
)
openmeteo = openmeteo_requests.Client(session=session)


class MeteoApi:
    def __init__(self, latitude: float, longitude: float):
        self.latitude = latitude
        self.longitude = longitude

    def current_forecast(self) -> CurrentWeather | None:
        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "current": [
                "temperature_2m",
                "is_day",
                "precipitation",
                "weather_code",
                "wind_speed_10m",
                "wind_direction_10m",
                "cloud_cover",
                "apparent_temperature",
            ],
            "daily": [
                "sunrise",
                "sunset",
            ],
            "wind_speed_unit": "mph",
            "timezone": "auto",
            "forecast_days": 1,
        }

        try:
            responses = openmeteo.weather_api(meteo_url, params=params)

            response = responses[0]
            print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
            print(f"Elevation: {response.Elevation()} m asl")
            print(f"Timezone: {response.Timezone()}{response.TimezoneAbbreviation()}")
            print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

            # Process current data.
            current = response.Current()
            if current is None:
                raise ValueError("Weather API response is missing current data")

            timestamp = current.Time()
            timezone = self._decode(response.Timezone())
            timezone_abbreviation = self._decode(response.TimezoneAbbreviation())

            # The order of variables will be the same as the order they were requested in
            temperature = MeteoApi.extract_meteo_current_value(current, 0)
            is_daytime = MeteoApi.extract_meteo_current_value(current, 1)
            precipitation = MeteoApi.extract_meteo_current_value(current, 2)
            weather_code = MeteoApi.extract_meteo_current_value(current, 3)
            wind_speed = MeteoApi.extract_meteo_current_value(current, 4)
            wind_degrees = MeteoApi.extract_meteo_current_value(current, 5)
            wind_direction, wind_arrow = self.wind_direction_label(wind_degrees)
            cloud_cover = MeteoApi.extract_meteo_current_value(current, 6)
            apparent_temperature = MeteoApi.extract_meteo_current_value(current, 7)

            daily = response.Daily()
            if daily is None:
                raise ValueError("Weather API response is missing daily data")

            # Sunrise/sunset are returned as unix timestamps, one per requested day
            sunrise = MeteoApi.extract_meteo_daily_value(daily, 0)[0]
            sunset = MeteoApi.extract_meteo_daily_value(daily, 1)[0]

            return CurrentWeather(
                timestamp=timestamp,
                timezone=timezone,
                timezone_abbreviation=timezone_abbreviation,
                temperature=temperature,
                is_daytime=is_daytime == 1,
                precipitation=format(precipitation, ".2f"),
                weather_code=int(weather_code),
                wind_speed=wind_speed,
                wind_degrees=int(wind_degrees),
                wind_direction=wind_direction,
                wind_arrow=wind_arrow,
                cloud_cover=cloud_cover,
                apparent_temperature=apparent_temperature,
                sunrise=sunrise,
                sunset=sunset,
            )
        except Exception as err:
            logger.error(f"Error fetching API data: {err}")

        return None

    # Helper to decode any byte values recieved from the Meteo API
    # TODO: move to helpers?
    def _decode(self, value: bytes | str | None) -> str:
        if isinstance(value, bytes):
            return value.decode("utf-8")
        return value or ""

    # Return a label and arrow for a wind direction in degrees (0-360)
    def wind_direction_label(self, degrees: float) -> tuple[str, str]:
        logger.info(f"wind deg {degrees}")
        directions = [
            ("N", "↓"),
            ("NNE", "⬋"),
            ("NE", "⬋"),
            ("ENE", "⬋"),
            ("E", "←"),
            ("ESE", "⬉"),
            ("SE", "⬉"),
            ("SSE", "⬉"),
            ("S", "↑"),
            ("SSW", "⬈"),
            ("SW", "⬈"),
            ("WSW", "⬈"),
            ("W", "→"),
            ("WNW", "⬊"),
            ("NW", "⬊"),
            ("NNW", "⬊"),
        ]
        index = round((degrees % 360) / 22.5) % 16
        return directions[index]

    @staticmethod
    def extract_meteo_current_value(current: VariablesWithTime, index: int) -> float:
        meteo_var = current.Variables(index)
        if meteo_var is None:
            raise ValueError(f"Weather API response is missing variable for index {index}")
        return meteo_var.Value()

    @staticmethod
    def extract_meteo_daily_value(daily: VariablesWithTime, index: int) -> list[int]:
        meteo_var = daily.Variables(index)
        if meteo_var is None:
            raise ValueError(f"Weather API response is missing daily variable for index {index}")
        return meteo_var.ValuesInt64AsNumpy().tolist()
