from dataclasses import dataclass


@dataclass
class CurrentWeather:
    timestamp: int
    timezone: str
    timezone_abbreviation: str
    temperature: float
    is_daytime: bool
    precipitation: str
    weather_code: int
    wind_speed: float
    wind_degrees: int
    wind_direction: str
    wind_arrow: str
    cloud_cover: float
    apparent_temperature: float
    sunrise: int
    sunset: int
