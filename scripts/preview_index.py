"""把指数折线 SVG 画成 PNG，用于肉眼检查。"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
FONT = "C:/Windows/Fonts/msyh.ttc"
SCALE = 2.0
W, H = 460, 232
BG = (10, 10, 22)
GRID = (30, 30, 48)
AXIS = (139, 149, 181)

local = lambda t: t.split("}")[-1]
f = ImageFont.truetype(FONT, int(10 * SCALE))


def render(svg_path: Path, out: Path):
    root = ET.parse(svg_path).getroot()
    img = Image.new("RGB", (int(W * SCALE), int(H * SCALE)), BG)
    d = ImageDraw.Draw(img, "RGBA")

    for el in root.iter():
        tag = local(el.tag)
        if tag == "line":
            d.line([(float(el.get("x1")) * SCALE, float(el.get("y1")) * SCALE),
                    (float(el.get("x2")) * SCALE, float(el.get("y2")) * SCALE)],
                   fill=GRID, width=1)
    for el in root.iter():
        if local(el.tag) != "polyline":
            continue
        style = el.get("style", "")
        color = (94, 234, 212)
        if "#a78bfa" in style:
            color = (167, 139, 250)
        elif "#67e8f9" in style:
            color = (103, 232, 249)
        elif "#f0abfc" in style:
            color = (240, 171, 252)
        pts = [(float(p.split(",")[0]) * SCALE, float(p.split(",")[1]) * SCALE)
               for p in el.get("points", "").split() if "," in p]
        if len(pts) > 1:
            d.line(pts, fill=color, width=2)
    for el in root.iter():
        if local(el.tag) != "circle":
            continue
        cx, cy, r = (float(el.get(k, 0)) * SCALE for k in ("cx", "cy", "r"))
        d.ellipse([cx - r * SCALE, cy - r * SCALE, cx + r * SCALE, cy + r * SCALE], fill=(255, 255, 255))
    for el in root.iter():
        if local(el.tag) != "text":
            continue
        txt = "".join(el.itertext())
        x, y = float(el.get("x", 0)) * SCALE, float(el.get("y", 0)) * SCALE
        anchor = el.get("text-anchor", "start")
        w = d.textlength(txt, font=f)
        if anchor == "end":
            x -= w
        elif anchor == "middle":
            x -= w / 2
        d.text((x, y), txt, font=f, fill=AXIS + (255,), anchor="ls")
    img.save(out)
    print("预览:", out.relative_to(ROOT))


for name in ("idx-a", "idx-b"):
    p = ROOT / "build" / f"{name}.svg"
    if p.exists():
        render(p, ROOT / "build" / f"{name}_preview.png")
