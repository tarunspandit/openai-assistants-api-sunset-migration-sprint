#!/usr/bin/env python3
"""Validate the revenue proof card without network access or third-party Python packages."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG = ROOT / "assets" / "assistants-api-migration-proof.svg"
PNG = ROOT / "assets" / "assistants-api-migration-proof.png"


def fail(message: str) -> None:
    raise AssertionError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def channel(value: int) -> float:
    normalized = value / 255.0
    return normalized / 12.92 if normalized <= 0.04045 else ((normalized + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    match = re.fullmatch(r"#([0-9A-Fa-f]{6})", hex_color)
    if not match:
        fail(f"invalid color: {hex_color}")
    raw = match.group(1)
    red, green, blue = (int(raw[index : index + 2], 16) for index in (0, 2, 4))
    return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)


def contrast(foreground: str, background: str) -> float:
    lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def validate_svg() -> None:
    if not SVG.is_file() or not PNG.is_file():
        fail("both SVG and PNG must exist")

    root = ET.parse(SVG).getroot()
    if root.attrib.get("width") != "1200" or root.attrib.get("height") != "630":
        fail("SVG must be exactly 1200x630")
    if root.attrib.get("role") != "img":
        fail("SVG must declare role=img")
    if root.attrib.get("aria-labelledby") != "title desc":
        fail("SVG must link its title and description")

    namespace = {"svg": "http://www.w3.org/2000/svg"}
    title = root.find("svg:title", namespace)
    description = root.find("svg:desc", namespace)
    if title is None or not (title.text or "").strip():
        fail("SVG title is missing")
    if description is None or len((description.text or "").strip()) < 80:
        fail("SVG description is missing or too short")

    serialized = SVG.read_text(encoding="utf-8")
    forbidden = ("<script", "<foreignObject", "<image", "javascript:", "data:", " href=", "xlink:href=")
    for token in forbidden:
        if token in serialized:
            fail(f"forbidden active or remote SVG content: {token}")

    required_claims = (
        "August 26, 2026",
        "$195 fixed",
        "2 business days",
        "Credential-free review",
        "Migration map",
        "Blockers",
        "Tools &amp; files",
        "Test &amp; rollout",
    )
    for claim in required_claims:
        if claim not in serialized:
            fail(f"missing required visual claim: {claim}")


def validate_png() -> None:
    command = [
        "magick",
        "identify",
        "-format",
        "%m|%w|%h|%[colorspace]|%[type]|%[depth]",
        str(PNG),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    actual = result.stdout.strip()
    expected = "PNG|1200|630|sRGB|TrueColor|8"
    if actual != expected:
        fail(f"unexpected PNG metadata: {actual!r}, expected {expected!r}")


def validate_contrast() -> dict[str, float]:
    checks = {
        "white_on_navy": ("#FFFFFF", "#071426"),
        "body_on_navy": ("#B9CDE0", "#071426"),
        "pink_on_burgundy": ("#FFB8C6", "#381B24"),
        "navy_on_cyan": ("#071426", "#57D3FF"),
        "navy_on_mint": ("#071426", "#7BE6B5"),
    }
    ratios = {name: contrast(foreground, background) for name, (foreground, background) in checks.items()}
    failing = {name: ratio for name, ratio in ratios.items() if ratio < 4.5}
    if failing:
        fail(f"contrast below WCAG AA 4.5:1: {failing}")
    return ratios


def main() -> int:
    validate_svg()
    validate_png()
    ratios = validate_contrast()
    print("visual_asset_validation=pass")
    print(f"svg_sha256={sha256(SVG)}")
    print(f"png_sha256={sha256(PNG)}")
    for name, ratio in sorted(ratios.items()):
        print(f"contrast_{name}={ratio:.2f}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, ET.ParseError, subprocess.CalledProcessError) as error:
        print(f"visual_asset_validation=fail: {error}", file=sys.stderr)
        raise SystemExit(1)
