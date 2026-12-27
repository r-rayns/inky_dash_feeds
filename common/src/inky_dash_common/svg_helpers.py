import os
from pathlib import Path


def collate_svg_files(assets_path: Path) -> dict:
    svg_path = assets_path / "svg"
    svg_files = {}
    for filename in os.listdir(svg_path):
        key = filename.replace(".svg", "")
        svg_files[key] = read_svg(svg_path, filename)

    return svg_files


def read_svg(path: Path, filename: str) -> str:
    svg = ""
    if filename.endswith(".svg"):
        svg_file_path = os.path.join(path, filename)
        with open(svg_file_path) as svg_file:
            svg = svg_file.read()
    return svg
