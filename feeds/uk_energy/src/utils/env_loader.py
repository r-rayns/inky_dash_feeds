import os
from pathlib import Path

from dotenv import load_dotenv
from inky_dash_common.logger import get_logger
from src.data.models import (
    IMPRESSION4,
    IMPRESSION5,
    IMPRESSION7,
    PHAT104,
    PHAT122,
    DisplayType,
    InkyDisplay,
)

logger = get_logger("inky_uk_energy")

load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")


class EnvConfig:
    active_displays: list[InkyDisplay]

    def __init__(self, active_displays):
        self.active_displays = active_displays


def validate_env():
    displays = {
        DisplayType.PHAT_104_RED: os.getenv(DisplayType.PHAT_104_RED.value) == "true",
        DisplayType.PHAT_104_YELLOW: os.getenv(DisplayType.PHAT_104_YELLOW.value) == "true",
        DisplayType.PHAT_104_BLACK: os.getenv(DisplayType.PHAT_104_BLACK.value) == "true",
        DisplayType.PHAT_122_RED: os.getenv(DisplayType.PHAT_122_RED.value) == "true",
        DisplayType.PHAT_122_YELLOW: os.getenv(DisplayType.PHAT_122_YELLOW.value) == "true",
        DisplayType.PHAT_122_BLACK: os.getenv(DisplayType.PHAT_122_BLACK.value) == "true",
        DisplayType.IMPRESSION_4: os.getenv(DisplayType.IMPRESSION_4.value) == "true",
        DisplayType.IMPRESSION_5: os.getenv(DisplayType.IMPRESSION_5.value) == "true",
        DisplayType.IMPRESSION_7: os.getenv(DisplayType.IMPRESSION_7.value) == "true",
    }

    env_config = EnvConfig(active_displays=[])

    toggled_display_types = [display.value for display, is_active in displays.items() if is_active]

    if not toggled_display_types:
        raise ValueError(
            f"You must set one of the following displays to true: "
            f"{', '.join(displays.keys())} in your .env file."
        )

    logger.info(f"Toggled displays: {toggled_display_types}")

    phat_104_types = (
        DisplayType.PHAT_104_BLACK,
        DisplayType.PHAT_104_YELLOW,
        DisplayType.PHAT_104_RED,
    )
    phat_122_types = (
        DisplayType.PHAT_122_BLACK,
        DisplayType.PHAT_122_YELLOW,
        DisplayType.PHAT_122_RED,
    )

    for display_str in toggled_display_types:
        display = DisplayType(display_str)
        if display in phat_104_types:
            env_config.active_displays.append(PHAT104(display))
        elif display in phat_122_types:
            env_config.active_displays.append(PHAT122(display))
        elif display == DisplayType.IMPRESSION_4:
            env_config.active_displays.append(IMPRESSION4())
        elif display == DisplayType.IMPRESSION_5:
            env_config.active_displays.append(IMPRESSION5())
        elif display == DisplayType.IMPRESSION_7:
            env_config.active_displays.append(IMPRESSION7())

    return env_config


try:
    env = validate_env()
except ValueError as e:
    logger.error(str(e))
    exit(1)
