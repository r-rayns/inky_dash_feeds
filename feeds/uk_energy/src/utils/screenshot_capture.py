import os

from inky_dash_common.logger import get_logger
from playwright.sync_api import sync_playwright

logger = get_logger("inky_uk_energy")


class ScreenshotCapture:
    def __init__(self):
        pass

    @staticmethod
    def take_screenshot(
        html_file_path: str, output_path: str, viewport_width: int, viewport_height: int
    ):
        with sync_playwright() as playwright:
            size = f"{viewport_width}x{viewport_height}"
            logger.info(f"Taking screenshot of {html_file_path} with viewport size {size}")
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_viewport_size({"width": viewport_width, "height": viewport_height})
            page.goto(f"file://{os.path.abspath(html_file_path)}")
            page.screenshot(path=output_path)
            logger.info(f"Screenshot saved to {output_path}")
            browser.close()
