from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import jinja2
from inky_dash_common.logger import get_logger
from inky_dash_common.shared_models import (
    IMPRESSION_SMALL,
    PALETTE_MAP,
    PHAT_212X104,
    PHAT_250X122,
    DisplayType,
    Palette,
)
from inky_dash_common.svg_helpers import collate_svg_files
from src.models.weather_model import CurrentWeather
from src.services.meteo_api import MeteoApi
from src.utils.env_loader import env
from src.utils.weather_icons import resolve_weather_icon

logger = get_logger("inky_weather")


class WeatherDisplay:
    file_path = Path(__file__).resolve()
    root_dir = file_path.parent.parent.parent
    assets_path = root_dir / "src" / "assets"
    styles_dir = root_dir / "src" / "templates" / "styles"
    base_css_path = styles_dir / "base.css"
    svg_files = dict()

    jinja_env: jinja2.Environment

    def __init__(self, jinja_env: jinja2.Environment):
        self.jinja_env = jinja_env
        self.api = MeteoApi(env.forecast_latitude, env.forecast_longitude)
        self.svg_files = collate_svg_files(self.assets_path)

    def fetch_weather(self) -> CurrentWeather | None:
        return self.api.current_forecast()

    def generate_html(self, display: DisplayType, weather_data: CurrentWeather) -> str:
        logger.info(f"Generating HTML for {display.value}")
        if display in PHAT_212X104:
            palette = PALETTE_MAP[display]
            return self.generate_html_for_phat(weather_data, palette, 212, 104)
        elif display in PHAT_250X122:
            palette = PALETTE_MAP[display]
            return self.generate_html_for_phat(weather_data, palette, 250, 122)
        elif display in IMPRESSION_SMALL:
            return self.generate_html_for_impression_small(weather_data)
        else:
            logger.warning(f"Display {display.value} is not currently supported.")

        return ""

    def generate_html_for_phat(
        self, weather_data: CurrentWeather, colour_palette: Palette, width: int, height: int
    ) -> str:
        template_name = "phat_template.html"
        logger.info(f"Generating HTML using template: {template_name}")

        template = self.jinja_env.get_template(template_name)
        return template.render(**self._build_context(weather_data), colourPalette=colour_palette)

    def generate_html_for_impression_small(self, weather_data: CurrentWeather) -> str:
        template_name = "impression_small_template.html"
        logger.info(f"Generating HTML using template: {template_name}")

        template = self.jinja_env.get_template(template_name)
        return template.render(**self._build_context(weather_data))

    def _build_context(self, weather_data: CurrentWeather) -> dict[str, Any]:
        dt = datetime.fromtimestamp(weather_data.timestamp, tz=ZoneInfo(weather_data.timezone))
        weather_icon = self.svg_files[
            resolve_weather_icon(weather_data.weather_code, weather_data.is_daytime)
        ]
        sunrise = datetime.fromtimestamp(weather_data.sunrise, tz=ZoneInfo(weather_data.timezone))
        sunset = datetime.fromtimestamp(weather_data.sunset, tz=ZoneInfo(weather_data.timezone))

        return {
            "timestamp": weather_data.timestamp,
            "time": dt.strftime("%H:%M"),
            "day": dt.strftime("%d"),
            "month": dt.strftime("%b"),
            "year": dt.strftime("%Y"),
            "dayOfWeek": dt.strftime("%a"),
            "sunrise": sunrise.strftime("%H:%M"),
            "sunset": sunset.strftime("%H:%M"),
            "sunriseIcon": self.svg_files["wi-sunrise"],
            "sunsetIcon": self.svg_files["wi-sunset"],
            "temperature": round(weather_data.temperature, 1),
            "isDayTime": weather_data.is_daytime,
            "precipitation": weather_data.precipitation,
            "precipitationIcon": self.svg_files["wi-raindrop"],
            "weatherCode": weather_data.weather_code,
            "weatherIcon": weather_icon,
            "windSpeed": round(weather_data.wind_speed, 1),
            "windDegrees": weather_data.wind_degrees,
            "windDirection": weather_data.wind_direction,
            "windArrow": weather_data.wind_arrow,
            "windIcon": self.svg_files["wi-wind-deg"],
            "apparentTemperature": round(weather_data.apparent_temperature, 1),
            "cloudCover": round(weather_data.cloud_cover),
            "cloudIcon": self.svg_files["wi-cloudy"],
            "baseStyle": self.base_css_path.read_text(),
        }
