import os
from pathlib import Path

from dotenv import load_dotenv
from inky_dash_common.logger import get_logger
from inky_dash_common.shared_models import DisplayType

logger = get_logger("inky_weather")

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")


class EnvConfig:
    active_displays: list[DisplayType]
    forecast_latitude: float
    forecast_longitude: float

    def __init__(self, displays, lat, lon):
        self.active_displays = displays
        self.forecast_latitude = lat
        self.forecast_longitude = lon


def validate_env():
    supported_displays: frozenset[DisplayType] = frozenset(
        [
            DisplayType.PHAT_212X104_MONO,
            DisplayType.PHAT_212X104_RED,
            DisplayType.PHAT_212X104_YELLOW,
            DisplayType.PHAT_250X122_MONO,
            DisplayType.PHAT_250X122_RED,
            DisplayType.PHAT_250X122_YELLOW,
            DisplayType.PHAT_250X122_REDYELLOW,
            DisplayType.IMPRESSION_4IN0_ACEP7,
            DisplayType.IMPRESSION_4IN0_SPECTRA6,
            DisplayType.IMPRESSION_5IN7_ACEP7,
        ]
    )

    latitude_env = os.getenv("LATITUDE", "")
    longitude_env = os.getenv("LONGITUDE", "")

    # Validate latitude
    try:
        latitude_value = float(latitude_env)
    except ValueError:
        latitude_value = None

    if latitude_value is None or latitude_value < -90 or latitude_value > 90:
        raise ValueError(f"Invalid latitude {latitude_env}")

    # Validate longitude
    try:
        longitude_value = float(longitude_env)
    except ValueError:
        longitude_value = None

    if longitude_value is None or longitude_value < -180 or longitude_value > 180:
        raise ValueError(f"Invalid longitude {longitude_env}")

    # Check selected displays are valid
    displays_env = os.getenv("DISPLAYS", None)
    if displays_env is None:
        raise ValueError(
            "Please set DISPLAYS environment variable in the .env file, choose from this list of "
            f"supported displays {', '.join(supported_displays)}"
        )

    displays_value = [display.strip() for display in displays_env.split(",")]
    try:
        selected_displays = [DisplayType(display) for display in displays_value]
    except ValueError as err:
        raise ValueError(
            f"Invalid entry in DISPLAYS ({err}). Choose from this list of supported displays "
            f"{', '.join(supported_displays)}"
        )

    # TODO this still seems to only print 1 display still if multiple are unsupported
    unsupported = [display for display in selected_displays if display not in supported_displays]
    if unsupported:
        raise ValueError(
            f"Unsupported display(s) {', '.join(display.value for display in unsupported)} "
            "in DISPLAYS. Choose from this list of supported displays "
            f"{', '.join(supported_displays)}"
        )

    env_config = EnvConfig(selected_displays, latitude_value, longitude_value)

    return env_config


try:
    env = validate_env()
except ValueError as e:
    logger.error(str(e))
    exit(1)
