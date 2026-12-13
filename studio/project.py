"""Paths shared by the artwork, music, font and offline builders."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
ASSETS = WEB / "assets"


def site_sources():
    """Include nested source files, never the generated JS bundles in assets/."""
    for pattern in ("*.html", "*.webmanifest", "*.js", "scripts/**/*.js", "styles/**/*.css"):
        yield from WEB.glob(pattern)
