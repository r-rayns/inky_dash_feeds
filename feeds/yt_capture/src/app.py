import argparse
import io
import subprocess
import threading
import time
from pathlib import Path

import schedule
import yt_dlp
from inky_dash_common.logger import get_logger
from inky_dash_common.server.image_server import serve_image
from PIL import Image

from src.env_loader import CROP, HEIGHT, REFRESH_RATE_MINUTES, WIDTH, YOUTUBE_URL

logger = get_logger("inky_yt_capture")

parser = argparse.ArgumentParser(description="Start the Inky YouTube Live Capture.")
parser.add_argument("--server", action="store_true", help="Hosts the generated image")
parser.add_argument("--port", type=int)
args = parser.parse_args()

root_dir = Path(__file__).resolve().parent.parent


def capture_latest_frame():
    try:
        stream_url = get_stream_url(YOUTUBE_URL)
        logger.debug(f"Using stream URL: {stream_url}")

        # cv2 and imageio require building from source on ARMv6 Raspberry Pi;
        # ffmpeg must be installed on the OS
        ffmpeg_process = subprocess.run(
            [
                "ffmpeg",
                "-i",
                stream_url,
                "-vframes",
                "1",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "-",
            ],
            capture_output=True,
            timeout=60,
        )

        if ffmpeg_process.returncode != 0:
            logger.error(
                f"ffmpeg failed (exit {ffmpeg_process.returncode}): "
                f"{ffmpeg_process.stderr.decode('utf-8', errors='replace')}"
            )
            return False

        if not ffmpeg_process.stdout:
            logger.error("ffmpeg produced no output")
            return False

        image_bytes = io.BytesIO(ffmpeg_process.stdout)
        image = Image.open(image_bytes)
        image = scale_image(image)
        image.save(root_dir / "latest_frame.png")
        logger.info("Latest frame captured and saved to disk")

        return True

    except subprocess.TimeoutExpired:
        logger.error("ffmpeg timed out after 60 seconds")
        return False
    except Exception as e:
        logger.error(f"Error could not capture frame: {e}")
        return False


def find_node() -> str | None:
    result = subprocess.run(
        ["bash", "-c", '. "$HOME/.nvm/nvm.sh" 2>/dev/null; which node 2>/dev/null'],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() or None


def get_stream_url(youtube_url: str) -> str:
    node_path = find_node()
    if not node_path:
        raise Exception("Node runtime not found, check Node is installed and available on PATH")

    options: dict = {
        "format": "best[ext=mp4]",
        "quiet": True,
        "js_runtimes": {"node": {"path": node_path}},
    }
    with yt_dlp.YoutubeDL(options) as ydl:  # type: ignore[arg-type]
        info = ydl.extract_info(youtube_url, download=False)
        return str(info["url"])  # type: ignore[index]


def scale_image(image: Image.Image) -> Image.Image:
    scale_w = WIDTH / image.width
    scale_h = HEIGHT / image.height
    scale = max(scale_w, scale_h)
    new_width = int(image.width * scale)
    new_height = int(image.height * scale)
    dimensions = f"{image.width}x{image.height} to {new_width}x{new_height}"
    logger.info(f"Scaling image from {dimensions} (scale: {scale})")
    image = image.resize((new_width, new_height))

    if CROP:
        logger.info(f"Cropping image to dimensions: {CROP}")
        image = image.crop(CROP)

    return image


if __name__ == "__main__":
    if args.server:
        port = args.port or 9143
        frame_path = root_dir / "latest_frame.png"

        def resolver(p: str) -> Path | None:
            return frame_path if p == "/latest_frame.png" else None

        threading.Thread(target=lambda: serve_image(port, resolver), daemon=True).start()

    schedule.every(REFRESH_RATE_MINUTES).minutes.do(capture_latest_frame)
    schedule.run_all()
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        pass
