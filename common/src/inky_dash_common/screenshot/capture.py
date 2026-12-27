from pathlib import Path
from types import TracebackType

from playwright.sync_api import Browser, Playwright, sync_playwright

from inky_dash_common.logger import get_logger

logger = get_logger("inky_dash_common")


class ScreenshotCapture:
    """Renders HTML files to PNGs with headless Chromium.

    Use as a context manager so one browser is shared by every capture in a run:

        with ScreenshotCapture() as screenshot:
            screenshot.capture(html_path, png_path, 250, 122)
    """

    _playwright: Playwright | None = None
    _browser: Browser | None = None

    def __enter__(self) -> "ScreenshotCapture":
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(headless=True)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._browser is not None:
            self._browser.close()
        if self._playwright is not None:
            self._playwright.stop()
        self._browser = None
        self._playwright = None

    def capture(
        self,
        html_path: Path | str,
        png_path: Path | str,
        width: int,
        height: int,
    ) -> None:
        """Screenshot html_path at width x height pixels into png_path.

        The PNG is written to a temporary file and renamed into place, so an
        image server reading png_path never sees a half-written file.
        """
        if self._browser is None:
            raise RuntimeError("ScreenshotCapture must be used inside a 'with' block")

        html_path = Path(html_path).resolve()
        png_path = Path(png_path)
        tmp_path = png_path.with_name(f".{png_path.name}.tmp")

        logger.info(f"Capturing {html_path.name} at {width}x{height}")
        page = self._browser.new_page(
            viewport={"width": width, "height": height},
        )
        try:
            page.goto(html_path.as_uri(), wait_until="load")
            page.screenshot(path=str(tmp_path), type="png")
        finally:
            page.close()

        tmp_path.replace(png_path)
        logger.info(f"Screenshot saved to {png_path}")
