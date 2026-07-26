import os
from pathlib import Path

from dotenv import load_dotenv
from inky_dash_common.logger import get_logger

logger = get_logger("inky_yt_capture")

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

_youtube_url = os.getenv("YOUTUBE_URL")
_width_str = os.getenv("DISPLAY_WIDTH")
_height_str = os.getenv("DISPLAY_HEIGHT")
REFRESH_RATE_MINUTES: int
CROP: tuple[int, int, int, int] | None = None

if not _youtube_url:
    logger.error(
        "Please provide a YouTube live video URL using the YOUTUBE_URL environment variable"
    )
    exit(1)
if not _width_str or not _height_str:
    logger.error(
        "Please provide the Inky display width & height "
        "using the DISPLAY_WIDTH & DISPLAY_HEIGHT environment variables"
    )
    exit(1)

YOUTUBE_URL: str = _youtube_url
WIDTH: int = int(_width_str)
HEIGHT: int = int(_height_str)

_refresh = os.getenv("REFRESH_RATE_MINUTES")
if _refresh is not None:
    try:
        REFRESH_RATE_MINUTES = int(_refresh)
    except ValueError:
        logger.error("REFRESH_RATE_MINUTES must be an integer")
        exit(1)
else:
    REFRESH_RATE_MINUTES = 10

if REFRESH_RATE_MINUTES < 2 or REFRESH_RATE_MINUTES > 1440:
    logger.error("REFRESH_RATE_MINUTES cannot be less than 2 minutes or greater than 1440 minutes")
    exit(1)

if os.getenv("CROP", "").lower() == "true":
    _left = os.getenv("CROP_LEFT")
    _top = os.getenv("CROP_TOP")
    _right = os.getenv("CROP_RIGHT")
    _bottom = os.getenv("CROP_BOTTOM")
    if not _left or not _top or not _right or not _bottom:
        logger.error(
            "Please provide 4 crop dimensions when using the CROP environment variable: "
            "CROP_LEFT CROP_TOP CROP_RIGHT CROP_BOTTOM"
        )
        exit(1)
    CROP = (int(_left), int(_top), int(_right), int(_bottom))

logger.info(f"Using YOUTUBE_URL: {YOUTUBE_URL}")
logger.info(f"Using WIDTH: {WIDTH}")
logger.info(f"Using HEIGHT: {HEIGHT}")
logger.info(f"Using REFRESH_RATE_MINUTES: {REFRESH_RATE_MINUTES}")
logger.info(f"Using CROP: {CROP}")
