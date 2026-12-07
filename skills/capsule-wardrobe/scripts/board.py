#!/usr/bin/env python3
"""Make a 720x900 outfit board from 2-4 product photos, for a style voting round.

Usage: python3 board.py <out.jpg> <img1> <img2> [<img3> [<img4>]]

Order them top, bottom, shoes, layer. Images can be files or https URLs. Needs Pillow.
"""
import io, os, sys
from PIL import Image, ImageOps

W, H, GAP, BG = 720, 900, 12, (246, 246, 243)


def load(src):
    if src.startswith(("http://", "https://")):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from product import fetch  # handles missing CA certificates
        src = io.BytesIO(fetch(src, "image/*")[0])
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, BG)
        bg.paste(im, mask=im.split()[3])
        return bg
    return im.convert("RGB")


def main():
    if not 4 <= len(sys.argv) <= 6:
        sys.exit(__doc__)
    out, imgs = sys.argv[1], [load(s) for s in sys.argv[2:]]
    n = len(imgs)
    half_w, half_h = (W - GAP) // 2, (H - GAP) // 2
    if n == 2:      # side by side
        cells = [(0, 0, half_w, H), (half_w + GAP, 0, half_w, H)]
    elif n == 3:    # top + bottom stacked on the left, shoes on the right
        cells = [(0, 0, half_w, half_h), (0, half_h + GAP, half_w, half_h), (half_w + GAP, 0, half_w, H)]
    else:           # 2x2: top, layer / bottom, shoes
        cells = [(0, 0, half_w, half_h), (0, half_h + GAP, half_w, half_h),
                 (half_w + GAP, half_h + GAP, half_w, half_h), (half_w + GAP, 0, half_w, half_h)]
    board = Image.new("RGB", (W, H), (255, 255, 255))
    for im, (x, y, w, h) in zip(imgs, cells):
        tile = Image.new("RGB", (w, h), BG)
        im.thumbnail((w - 16, h - 16), Image.LANCZOS)
        tile.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        board.paste(tile, (x, y))
    board.save(out, quality=86)
    print("saved", out)


if __name__ == "__main__":
    main()
