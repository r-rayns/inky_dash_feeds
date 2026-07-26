from datetime import datetime, timedelta

import requests
from inky_dash_common.logger import get_logger
from pytz import timezone
from src.data.models import CarbonIntensityIndex, EnergyData, GenerationMix

logger = get_logger("inky_uk_energy")


class EnergyDataClient:
    def __init__(self):
        pass

    @staticmethod
    def current_energy_data(sort_generation_mix=True) -> EnergyData:
        res = requests.get("https://api.carbonintensity.org.uk/generation").json()
        latest_energy_data: EnergyData = res.get("data")
        if sort_generation_mix:
            latest_energy_data["generationmix"] = EnergyDataClient.sort_generation_mix(
                latest_energy_data.get("generationmix")
            )

        return latest_energy_data

    @staticmethod
    def previous_energy_data(
        current_from_utc: datetime, current_to_utc: datetime, sort_generation_mix=True
    ) -> EnergyData:
        # The API returns data in 30 minute intervals.
        # Subtract 29 minutes from "from" to avoid overlapping into an earlier interval.
        previous_from_utc = (current_from_utc - timedelta(minutes=29)).strftime("%Y-%m-%dT%H:%MZ")
        previous_to_utc = (current_to_utc - timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%MZ")
        res = requests.get(
            f"https://api.carbonintensity.org.uk/generation/{previous_from_utc}/{previous_to_utc}"
        ).json()
        logger.info(
            f"Retrieved previous energy data from {previous_from_utc} to {previous_to_utc} (UTC)"
        )
        previous_energy_data: EnergyData = res.get("data")[0]
        if sort_generation_mix:
            previous_energy_data["generationmix"] = EnergyDataClient.sort_generation_mix(
                previous_energy_data.get("generationmix")
            )

        return previous_energy_data

    @staticmethod
    def sort_generation_mix(generation_mix: list[GenerationMix]) -> list[GenerationMix]:
        generation_mix.sort(key=lambda gen: (-gen.get("perc"), gen.get("fuel")))

        other_fuel = next((mix for mix in generation_mix if mix.get("fuel") == "other"), None)
        if other_fuel:
            generation_mix.remove(other_fuel)
            generation_mix.append(other_fuel)

        return generation_mix

    @staticmethod
    def current_carbon_intensity_index() -> CarbonIntensityIndex:
        res = requests.get("https://api.carbonintensity.org.uk/intensity").json()
        intensity_data = res.get("data")[0]
        return intensity_data.get("intensity").get("index")

    @staticmethod
    def past_24h_energy_data() -> list[EnergyData]:
        now = datetime.now(timezone("UTC")).strftime("%Y-%m-%dT%H:%MZ")
        logger.info(f"Retrieving past 24h energy data from {now} (UTC)")
        res = requests.get(f"https://api.carbonintensity.org.uk/generation/{now}/pt24h").json()
        past_energy_data = res.get("data")

        return past_energy_data
