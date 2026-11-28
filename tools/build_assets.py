"""Compile font glyph masks and simplified coastlines for the offline renderer."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
from struct import pack
from zlib import compress

from PIL import ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
INPUTS = {
    "Fraunces.ttf": "177ff6c0f14e5550a3c624247cd1189611d4eb65d000b14944c63d967958abbb",
    "SourceSans3-Regular.ttf": "4644c81b86ec9caaa76b634889968ed3c4f4f52f054855933acc7c2b21e53b0f",
    "SourceSans3-Bold.ttf": "9214b9d95e4231c609802815c2646c98174e2102d0d37f88978a7f8e71006e6a",
    "IBMPlexMono-SemiBold.ttf": "d3c38e55c78f5b0f28009fddba4834ec503278936a5986032424c9bd2d23aa46",
    "ne_110m_land.geojson": "9e0729ee253ca7d7a5c4ae9395fb1902264c5377c52e224d13dd85010e2835d9",
    "Fraunces-OFL.txt": "bdf4c22802eaf804f998195871c6b8938aac2ac14b2d78a8bd66a6f1eced833b",
    "SourceSans3-OFL.txt": "56af9b9c6715597e458284a474dc118a50a4150e9d547c70f7b4a33c3e6a9328",
    "IBMPlexMono-OFL.txt": "7e6b2818edbd8f6a01ae80641cc8f16a51080d08fb4e532be3a0b6f74adb07da",
}
FONTS = {
    "f": ("Fraunces.ttf", [12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 24, 25, 27, 29, 31, 35, 36, 41, 56, 59, 62, 65, 68, 73]),
    "r": ("SourceSans3-Regular.ttf", list(range(8, 21))),
    "b": ("SourceSans3-Bold.ttf", list(range(8, 22))),
    "m": ("IBMPlexMono-SemiBold.ttf", list(range(7, 19))),
}
CHARS = "".join(chr(code) for code in range(32, 127)) + " éÉáíóşü’‘“”–—−€°×·"


def build_fonts(originals):
    rows = []
    for family, (filename, sizes) in FONTS.items():
        for size in sizes:
            font = ImageFont.truetype(originals / filename, size, layout_engine=ImageFont.Layout.BASIC)
            if family == "f":
                font.set_variation_by_axes([size, 720, 20, 1])
            for char in CHARS:
                mask, (dx, dy) = font.getmask2(char, mode="L", anchor="ls")
                w, h = mask.size
                rows.append(pack(">cBHbbBBH", family.encode(), size, ord(char),
                                 dx, dy, w, h, round(font.getlength(char) * 64)))
                rows.append(bytes(mask))
    (ASSETS / "type.bin").write_bytes(compress(b"".join(rows), 9))


def build_land(originals):
    doc = json.loads((originals / "ne_110m_land.geojson").read_text(encoding="utf8"))
    rings = []
    for feature in doc["features"]:
        g = feature["geometry"]
        polygons = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for polygon in polygons:
            ring = [(round(lon * 100), round(lat * 100)) for lon, lat in polygon[0]]
            rings.append(pack(">H", len(ring)) + b"".join(pack(">hh", *p) for p in ring))
    (ASSETS / "land.bin").write_bytes(compress(b"".join(rings), 9))


def main():
    args = ArgumentParser(description=__doc__)
    args.add_argument("originals", type=Path, help="Directory with the original font and Natural Earth files")
    originals = args.parse_args().originals
    for name, expected in INPUTS.items():
        digest = sha256((originals / name).read_bytes()).hexdigest()
        if digest != expected:
            raise ValueError(f"Unexpected input bytes for {name}: {digest}")
    build_fonts(originals)
    build_land(originals)
    for name in INPUTS:
        if name.endswith("-OFL.txt"):
            copyfile(originals / name, ASSETS / name)


if __name__ == "__main__":
    main()
