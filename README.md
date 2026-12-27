# Inky Dash Feeds

A collection of image feed plugins for [Inky Dash](https://github.com/rrayns/inky_dash), a web interface for Pimoroni's Raspberry Pi ePaper displays.

Each feed generates an image that Inky Dash's **Image Feed** mode can poll and display, updating automatically when the image changes.

## Feeds 🖼️

| Feed                           | Description                                                                 |
| ------------------------------ | --------------------------------------------------------------------------- |
| [yt_capture](feeds/yt_capture) | Captures the latest frame from a YouTube live stream                        |
| [uk_energy](feeds/uk_energy)   | Displays the current UK energy generation mix from the Carbon Intensity API |
| [weather](feeds/weather)       | Displays the current weather for your location from the Open-Meteo API      |

## Install 🫙

- Clone the repo
- Configure the .env file for the feed you wish to run (examples for each feed in .env.example)
- Run the install script (as sudo)
- When prompted select the feed you want to install

```bash
chmod +x install.sh
sudo ./install.sh
```

### Post-Install

Once up and running, browse to the [Inky Dash](https://github.com/rrayns/inky_dash) web interface and configure the Image Feed using the feeds URL.

### Uninstall

Run the install script but with the `uninstall` flag then select the feed you wish to uninstall.

```bash
sudo ./install.sh --uninstall
```

### Update

Run the install script but with the `update` flag then select the feed you wish to update.
The update process will pull down the latest changes, install the latest dependencies and restart the feed service.

```bash
sudo ./install.sh --update
```

## Development 🧑‍💻

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/rrayns/inky_dash_feeds.git
cd inky_dash_feeds

# Install all feeds
uv sync

# Or install a single feed's dependencies only
uv sync --package inky-yt-capture
uv sync --package inky-uk-energy
uv sync --package inky-weather
```

## Running a feed

Each feed is configured via a `.env` file in its directory. Copy the example and fill in your values:

```bash
cp feeds/yt_capture/.env.example feeds/yt_capture/.env
# edit feeds/yt_capture/.env

cp feeds/uk_energy/.env.example feeds/uk_energy/.env
# edit feeds/uk_energy/.env

cp feeds/weather/.env.example feeds/weather/.env
# edit feeds/weather/.env
```

Then run from the feed's directory:

```bash
# YouTube capture feed
cd feeds/yt_capture
uv run python -m src.app --server --port 9143

# UK energy feed
cd feeds/uk_energy
uv run python -m src.app --server --port 9000

# Weather feed
cd feeds/weather
uv run python -m src.app --server --port 9001
```

The `--server` flag starts a local HTTP server that serves the generated image. Point Inky Dash's Image Feed URL to `http://<your-pi-ip>:<port>/<image-path>`.

| Feed       | Default port | Image path                                    |
| ---------- | ------------ | --------------------------------------------- |
| yt_capture | 9143         | `/latest_frame.png`                           |
| uk_energy  | 9000         | `/screenshots/energy_data_<display_type>.png` |
| weather    | 9001         | `/screenshots/weather_forecast_<display>.png` |

See each feed's own README for full configuration options.
