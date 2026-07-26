import argparse
import threading
import time
from pathlib import Path

import jinja2
import schedule
from inky_dash_common.logger import get_logger
from inky_dash_common.server.image_server import serve_image

from src.data.models import DisplayRange
from src.services.energy_data_composer import EnergyDataComposer
from src.utils.env_loader import env
from src.utils.screenshot_capture import ScreenshotCapture

logger = get_logger("inky_uk_energy")

parser = argparse.ArgumentParser(description="Start the Inky UK Energy image generator.")
parser.add_argument("--server", action="store_true", help="Hosts the generated image")
parser.add_argument("--port", type=int)

args = parser.parse_args()

root_dir = Path(__file__).resolve().parent.parent
template_dir = root_dir / "src" / "templates"

jinja_env: jinja2.Environment = jinja2.Environment(
    loader=jinja2.FileSystemLoader(template_dir),
    autoescape=jinja2.select_autoescape(["html", "xml"]),
)


def try_generate_energy_data_image(file_name: str = "energy_data"):
    try:
        energy_data_composer = EnergyDataComposer(jinja_env)
        for display in env.active_displays:
            if display.range is DisplayRange.IMPRESSION:
                energy_data_html = energy_data_composer.generate_html_for_impression()
            else:
                assert display.palette is not None
                energy_data_html = energy_data_composer.generate_html_for_phat(display.palette)

            display_type = display.type.lower()
            html_path = root_dir / "generated_html" / f"{file_name}_{display_type}.html"
            png_path = root_dir / "screenshots" / f"{file_name}_{display_type}.png"

            with open(html_path, "w") as f:
                f.write(energy_data_html)

            ScreenshotCapture.take_screenshot(
                str(html_path), str(png_path), display.width, display.height
            )

    except Exception as err:
        logger.exception(err)
        logger.error(f"Error generating image: ${err}")


if __name__ == "__main__":
    if args.server:
        port = args.port or 9000
        threading.Thread(
            target=lambda: serve_image(
                port,
                lambda p: (
                    (root_dir / p.lstrip("/"))
                    if p.startswith("/screenshots/") and p.endswith(".png")
                    else None
                ),
            ),
            daemon=True,
        ).start()

    try_generate_energy_data_image()
    schedule.every().hour.at(":00", "Europe/London").do(try_generate_energy_data_image)
    schedule.every().hour.at(":15", "Europe/London").do(try_generate_energy_data_image)
    schedule.every().hour.at(":30", "Europe/London").do(try_generate_energy_data_image)
    schedule.every().hour.at(":45", "Europe/London").do(try_generate_energy_data_image)
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        pass
