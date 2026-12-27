# Map Open-Meteo WMO weather codes to weather icons (erikflowers.github.io/weather-icons)
# returns day icon, night icon
WEATHER_ICON_MAP: dict[int, tuple[str, str]] = {
    # Clear sky
    0: ("wi-day-sunny", "wi-night-clear"),
    # Mainly clear (icon name is misleading here)
    1: ("wi-day-sunny-overcast", "wi-night-alt-partly-cloudy"),
    # Partly cloudy
    2: ("wi-day-cloudy", "wi-night-alt-cloudy"),
    # Overcast
    3: ("wi-cloudy", "wi-cloudy"),
    # Fog
    45: ("wi-day-fog", "wi-night-fog"),
    # Depositing rime fog (icy fog)
    48: ("wi-day-fog", "wi-night-fog"),
    # Drizzle: Light intensity
    51: ("wi-day-sprinkle", "wi-night-alt-sprinkle"),
    # Drizzle: Moderate intensity
    53: ("wi-day-sprinkle", "wi-night-alt-sprinkle"),
    # Drizzle: Dense intensity
    55: ("wi-day-sprinkle", "wi-night-alt-sprinkle"),
    # Freezing Drizzle: Light intensity
    56: ("wi-day-sleet", "wi-night-alt-sleet"),
    # Freezing Drizzle: Dense intensity
    57: ("wi-day-sleet", "wi-night-alt-sleet"),
    # Rain: Slight intensity
    61: ("wi-day-rain", "wi-night-alt-rain"),
    # Rain: Moderate intensity
    63: ("wi-day-rain", "wi-night-alt-rain"),
    # Rain: Heavy intensity
    65: ("wi-day-rain", "wi-night-alt-rain"),
    # Freezing Rain: Light intensity
    66: ("wi-day-rain-mix", "wi-night-alt-rain-mix"),
    # Freezing Rain: Heavy intensity
    67: ("wi-day-rain-mix", "wi-night-alt-rain-mix"),
    # Snow fall: Slight intensity
    71: ("wi-day-snow", "wi-night-alt-snow"),
    # Snow fall: Moderate intensity
    73: ("wi-day-snow", "wi-night-alt-snow"),
    # Snow fall: Heavy intensity
    75: ("wi-snow", "wi-snow"),
    # Snow grains
    77: ("wi-day-snow", "wi-night-alt-snow"),
    # Rain showers: Slight
    80: ("wi-day-showers", "wi-night-alt-showers"),
    # Rain showers: Moderate
    81: ("wi-day-showers", "wi-night-alt-showers"),
    # Rain showers: Violent
    82: ("wi-showers", "wi-showers"),
    # Snow showers slight
    85: ("wi-day-snow-wind", "wi-night-alt-snow-wind"),
    # Snow showers heavy
    86: ("wi-day-snow-wind", "wi-night-alt-snow-wind"),
    # Thunderstorm: Slight or moderate
    95: ("wi-day-thunderstorm", "wi-night-alt-thunderstorm"),
    # Thunderstorm with slight hail
    96: ("wi-day-sleet-storm", "wi-night-alt-sleet-storm"),
    # Thunderstorm with heavy hail
    99: ("wi-day-sleet-storm", "wi-night-alt-sleet-storm"),
}

DEFAULT_ICON = ("wi-na", "wi-na")


def resolve_weather_icon(weather_code: int, is_daytime: bool) -> str:
    day_icon, night_icon = WEATHER_ICON_MAP.get(weather_code, DEFAULT_ICON)
    return day_icon if is_daytime else night_icon
