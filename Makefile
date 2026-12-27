.PHONY: generate-requirements

generate-requirements:
	uv export --package inky-yt-capture --format requirements-txt --no-hashes --no-dev > feeds/yt_capture/requirements.txt
	uv export --package inky-uk-energy --format requirements-txt --no-hashes --no-dev > feeds/uk_energy/requirements.txt
	uv export --package inky-weather --format requirements-txt --no-hashes --no-dev > feeds/weather/requirements.txt
