"""Every image the README, the docs and the site show exists, and every figure has its credit."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
IMAGE = r"[^\s\"')#?]+\.(?:png|jpe?g|svg|gif|webp)"
RAW = "https://raw.githubusercontent.com/kanilabs/zimankit/main/"


def site_path(ref: str) -> Path:
    """Where a path used in site/pages/ comes from: the build copies assets/brand and assets/maps."""
    for prefix in ("brand/", "maps/"):
        if ref.startswith(prefix):
            return ROOT / "assets" / ref
    return ROOT / "site" / ref


def test_readme_images_exist():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    refs = re.findall(re.escape(RAW) + "(" + IMAGE + ")", text)
    assert refs
    missing = [r for r in refs if not (ROOT / r).is_file()]
    assert not missing, missing


def test_docs_images_exist():
    missing, seen = [], 0
    for md in (ROOT / "docs").rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        refs = re.findall(r"!\[[^\]]*\]\((" + IMAGE + r")\)", text) + re.findall(r'<img src="(' + IMAGE + ')"', text)
        seen += len(refs)
        for ref in refs:
            if not ref.startswith("http") and not (md.parent / ref).resolve().is_file():
                missing.append(f"{md.relative_to(ROOT)}: {ref}")
    assert seen and not missing, missing


def test_site_images_exist():
    missing = []
    for page in (ROOT / "site" / "pages").glob("*.html"):
        for ref in re.findall(r'(?:src|href)="(' + IMAGE + ')"', page.read_text(encoding="utf-8")):
            if not ref.startswith(("http", "/")) and not site_path(ref).is_file():
                missing.append(f"{page.name}: {ref}")
    assert not missing, missing


@pytest.mark.parametrize("folder", ["maps", "figures"])
def test_every_figure_has_a_credit(folder):
    path = ROOT / "assets" / folder
    listing = (path / "README.md").read_text(encoding="utf-8")
    images = [p.name for p in path.iterdir() if re.fullmatch(IMAGE, p.name)]
    assert images
    assert not [n for n in images if f"`{n}`" not in listing]
