import argparse
import threading
import time
from pathlib import Path

import jinja2
import schedule
from inky_dash_common.logger import get_logger
from inky_dash_common.screenshot import ScreenshotCapture
from inky_dash_common.server.image_server import serve_image
from inky_dash_common.shared_models import DISPLAY_SIZES

from src.services.weather_display import WeatherDisplay
from src.utils.env_loader import env

logger = get_logger("inky_weather")

logger.info(f"Active displays: {env.active_displays}")
parser = argparse.ArgumentParser(description="Start the Inky Weather image generator.")
parser.add_argument("--server", action="store_true", help="Hosts the generated image")
parser.add_argument("--port", type=int)

args = parser.parse_args()

root_dir = Path(__file__).resolve().parent.parent
template_dir = root_dir / "src" / "templates"

jinja_env: jinja2.Environment = jinja2.Environment(
    loader=jinja2.FileSystemLoader(template_dir),
    autoescape=jinja2.select_autoescape(["html", "xml"]),
)


def generate_weather_forecast(file_name: str = "weather_forecast"):
    try:
        weather_display = WeatherDisplay(jinja_env)

        # One API call per run, shared by every display
        weather_data = weather_display.fetch_weather()
        if weather_data is None:
            logger.error("No weather data, skipping this run")
            return

        with ScreenshotCapture() as screenshot:
            for display_type in env.active_displays:
                weather_html = weather_display.generate_html(display_type, weather_data)
                if not weather_html:
                    continue

                html_path = root_dir / "generated_html" / f"{file_name}_{display_type.value}.html"
                png_path = root_dir / "screenshots" / f"{file_name}_{display_type.value}.png"

                with open(html_path, "w") as f:
                    f.write(weather_html)

                width, height = DISPLAY_SIZES[display_type]
                screenshot.capture(html_path, png_path, width, height)

    except Exception as err:
        logger.exception(err)
        logger.error(f"Error generating weather forecast: {err}")


def path_resolver(path: str):
    if path.startswith("/screenshots/") and path.endswith(".png"):
        return root_dir / path.lstrip("/")
    else:
        return None


if __name__ == "__main__":
    if args.server:
        port = args.port or 9001
        logger.info(f"The generated weather image will be hosted on server port {port}")

        threading.Thread(
            target=lambda: serve_image(port, path_resolver),
            daemon=True,
        ).start()

    generate_weather_forecast()
    for minute in (":00", ":15", ":30", ":45"):
        schedule.every().hour.at(minute).do(generate_weather_forecast)
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        pass
