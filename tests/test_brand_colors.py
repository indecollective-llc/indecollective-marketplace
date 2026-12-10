import json
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
COLORS = ROOT / "base/skills/ic-pipeline-coach/scripts/brand_colors.py"


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True)


def make_pptx(path):
    slide = ('<p:sld>' + '<a:srgbClr val="1F3A5F"/>' * 5
             + '<a:srgbClr val="E0A030"/>' * 3 + '</p:sld>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("ppt/slides/slide1.xml", slide)


def test_deck_colors_most_used(tmp_path):
    deck = tmp_path / "brand.pptx"
    make_pptx(deck)
    res = run(COLORS, deck)
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["colors"][0] == "1F3A5F"
    assert "theme" in data


def test_image_colors_skips_white(tmp_path):
    img = Image.new("RGB", (100, 100), "white")
    img.paste((31, 58, 95), (0, 0, 40, 40))
    p = tmp_path / "brand.png"
    img.save(p)
    res = run(COLORS, p)
    assert res.returncode == 0, res.stderr
    colors = json.loads(res.stdout)["colors"]
    assert colors and "FFFFFF" not in colors
    r, g, b = (int(colors[0][i:i + 2], 16) for i in (0, 2, 4))
    assert b > r and b > 60
