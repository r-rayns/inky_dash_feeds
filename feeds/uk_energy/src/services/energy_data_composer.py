import os
from datetime import datetime
from pathlib import Path

import jinja2
import pytz
from inky_dash_common.logger import get_logger
from src.data.energy_data_client import EnergyDataClient
from src.data.models import EnergyData, GenerationMix, PhatColourPalette, valid_fuel_types

logger = get_logger("inky_uk_energy")


class EnergyDataComposer:
    file_path = Path(__file__).resolve()
    assets_path = file_path.parent.parent / "assets"
    root_dir = file_path.parent.parent.parent
    styles_dir = root_dir / "src" / "templates" / "styles"
    base_css_path = styles_dir / "base.css"

    jinja_env: jinja2.Environment

    def __init__(self, jinja_env: jinja2.Environment):
        self.jinja_env = jinja_env

    def generate_html_for_impression(self) -> str:
        template_name = "impression_template.html"
        logger.info(f"Generating HTML using template: {template_name}")

        template = self.jinja_env.get_template(template_name)

        generation_mix, from_datetime, to_datetime, previous_mix_by_fuel = (
            self._get_current_and_previous_generation_mix()
        )
        intensity_index = EnergyDataClient.current_carbon_intensity_index()
        past_24h_energy_data = EnergyDataClient.past_24h_energy_data()
        svg_files = self.collate_svg_files()

        context = {
            "from_time": from_datetime.astimezone(pytz.timezone("Europe/London")).strftime("%H:%M"),
            "to_time": to_datetime.astimezone(pytz.timezone("Europe/London")).strftime("%H:%M"),
            "date": to_datetime.strftime("%d-%b-%Y"),
            "top_row_generation_mix": generation_mix[:3],
            "middle_row_generation_mix": generation_mix[3:6],
            "bottom_row_generation_mix": generation_mix[6:],
            "previous_mix_by_fuel": previous_mix_by_fuel,
            "valid_fuel_types": valid_fuel_types,
            "intensity_index": intensity_index.replace(" ", "-").lower(),
            "intensity_index_label": intensity_index,
            "svg_files": svg_files,
            "past_24h_energy_data": past_24h_energy_data,
            "base_css": self.base_css_path.read_text(),
        }

        return template.render(**context)

    def generate_html_for_phat(self, colour_palette: PhatColourPalette) -> str:
        template_name = "phat_template.html"
        logger.info(f"Generating HTML using template: {template_name}")

        template = self.jinja_env.get_template(template_name)

        generation_mix, from_datetime, to_datetime, previous_mix_by_fuel = (
            self._get_current_and_previous_generation_mix()
        )
        intensity_index = EnergyDataClient.current_carbon_intensity_index()
        svg_files = self.collate_svg_files()

        context = {
            "from_time": from_datetime.astimezone(pytz.timezone("Europe/London")).strftime("%H:%M"),
            "to_time": to_datetime.astimezone(pytz.timezone("Europe/London")).strftime("%H:%M"),
            "date": to_datetime.strftime("%d-%b-%Y"),
            "top_row_generation_mix": generation_mix[:3],
            "middle_row_generation_mix": generation_mix[3:6],
            "bottom_row_generation_mix": generation_mix[6:],
            "previous_mix_by_fuel": previous_mix_by_fuel,
            "valid_fuel_types": valid_fuel_types,
            "intensity_index": intensity_index.replace(" ", "-").lower(),
            "intensity_index_label": intensity_index,
            "svg_files": svg_files,
            "base_css": self.base_css_path.read_text(),
            "colour_palette": colour_palette,
        }

        return template.render(**context)

    @staticmethod
    def _get_current_and_previous_generation_mix() -> tuple[
        list[GenerationMix], datetime, datetime, dict[str, float]
    ]:
        latest_energy_data: EnergyData = EnergyDataClient.current_energy_data(
            sort_generation_mix=True
        )

        generation_mix: list[GenerationMix] = latest_energy_data.get("generationmix")
        from_datetime_utc = datetime.strptime(
            latest_energy_data.get("from"), "%Y-%m-%dT%H:%MZ"
        ).replace(tzinfo=pytz.utc)
        to_datetime_utc = datetime.strptime(
            latest_energy_data.get("to"), "%Y-%m-%dT%H:%MZ"
        ).replace(tzinfo=pytz.utc)

        previous_energy_data = EnergyDataClient.previous_energy_data(
            from_datetime_utc, to_datetime_utc, sort_generation_mix=False
        )
        previous_generation_mix: list[GenerationMix] = previous_energy_data.get("generationmix")
        previous_mix_by_fuel = {mix.get("fuel"): mix.get("perc") for mix in previous_generation_mix}

        return generation_mix, from_datetime_utc, to_datetime_utc, previous_mix_by_fuel

    def collate_svg_files(self) -> dict:
        svg_path = self.assets_path / "svg"
        svg_files = {}
        for filename in os.listdir(svg_path):
            if filename.endswith(".svg"):
                svg_file_path = os.path.join(svg_path, filename)
                with open(svg_file_path) as svg:
                    key = filename.replace(".svg", "")
                    svg_files[key] = svg.read()

        return svg_files
