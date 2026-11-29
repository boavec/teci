"""生成站点图标（favicon）：深空底 + 靛蓝到紫的圆角方块 + 白色 T。

小尺寸下渐变和大字号最容易糊，所以刻意用纯白粗体 T 压在品牌渐变底上，
16px 也能认出来。
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site"

BOLD = ["C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/simhei.ttf"]


def font(size: int) -> ImageFont.FreeTypeFont:
    for c in BOLD:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    raise SystemExit("找不到可用字体")


def rounded_gradient(size: int) -> Image.Image:
    """靛蓝 → 紫的斜向渐变，裁成圆角方块。"""
    grad = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(grad)
    c1 = (79, 70, 229)    # indigo-600
    c2 = (124, 58, 237)   # violet-600
    for i in range(size * 2):
        t = i / (size * 2 - 1)
        col = tuple(int(c1[k] * (1 - t) + c2[k] * t) for k in range(3))
        d.line([(i, 0), (0, i)], fill=col)

    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(size * 0.22), fill=255
    )
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)
    return out


def draw_t(size: int) -> Image.Image:
    img = rounded_gradient(size)
    d = ImageDraw.Draw(img)
    f = font(int(size * 0.72))
    txt = "T"
    bbox = f.getbbox(txt)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (size - w) / 2 - bbox[0]
    y = (size - h) / 2 - bbox[1]
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 255))
    return img


def main() -> None:
    made = []
    for size in (512, 180, 32):
        img = draw_t(size)
        name = f"favicon-{size}.png" if size != 180 else "favicon-180.png"
        path = OUT_DIR / name
        img.save(path, "PNG", optimize=True)
        made.append((name, path.stat().st_size))

    for name, size in made:
        print(f"生成：site/{name}  {size/1024:.1f} KB")


if __name__ == "__main__":
    main()
