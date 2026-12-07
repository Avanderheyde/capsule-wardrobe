#!/usr/bin/env python3
"""Get a product's details and photo from its page.

Usage:
  python3 product.py <product url> [<out.jpg>] [--color navy] [--pick N]
  python3 product.py --image <image url or local file> <out.jpg>

Prints title, price, colours and sizes in stock. With <out.jpg>, saves the photo as a 720x900 jpg on a light background.
Works on Shopify stores via <url>.js / <url>.json, and falls back to the page's og:image. Needs Pillow.
"""
import argparse, html, io, json, re, sys, urllib.error, urllib.request
from urllib.parse import urlsplit, urlunsplit

# Identify honestly. Stores that block scripts get opened in the agent's browser tool instead.
UA = "capsule-wardrobe/1.0 (personal wardrobe helper)"


def fetch(url, accept="*/*"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read(), r.headers.get("Content-Type", "")
    except urllib.error.URLError as e:
        if "CERTIFICATE" not in str(e):
            raise
    # Some Python installs (python.org on macOS) have no CA certificates; curl uses the system's.
    import subprocess, tempfile, os
    with tempfile.NamedTemporaryFile(delete=False) as t:
        tmp = t.name
    try:
        r = subprocess.run(["curl", "-sSL", "--max-time", "20", "-A", UA, "-H", f"Accept: {accept}", "-o", tmp,
                            "-w", "%{http_code} %{content_type}", url], capture_output=True, text=True)
        code, _, ctype = r.stdout.partition(" ")
        if r.returncode or not code.startswith("2"):
            raise OSError(f"HTTP {code or r.stderr.strip()}")
        with open(tmp, "rb") as f:
            return f.read(), ctype
    finally:
        os.unlink(tmp)


def absolute(u):
    return "https:" + u if u.startswith("//") else u


def shopify(url):
    p = urlsplit(url)
    base = urlunsplit((p.scheme, p.netloc, p.path.rstrip("/"), "", ""))
    if "/products/" not in base:
        return None
    for suffix in (".js", ".json"):
        try:
            body, ctype = fetch(base + suffix, "application/json")
            data = json.loads(body)
        except Exception:
            continue
        prod = data.get("product", data)
        if not prod.get("variants"):
            continue
        imgs = prod.get("images") or []
        imgs = [absolute(i if isinstance(i, str) else i.get("src", "")) for i in imgs]
        currency_cents = suffix == ".js"
        variants = []
        for v in prod["variants"]:
            price = v.get("price")
            if currency_cents and isinstance(price, int):
                price = f"{price / 100:.2f}"
            fi = v.get("featured_image")
            variants.append({
                "title": v.get("title") or v.get("option1"),
                "available": v.get("available", True),
                "price": price,
                "image": absolute(fi["src"]) if isinstance(fi, dict) and fi.get("src") else None,
            })
        return {"title": prod.get("title"), "vendor": prod.get("vendor"), "images": imgs,
                "variants": variants, "options": prod.get("options"), "source": "shopify" + suffix}
    return None


def og(url):
    body, _ = fetch(url, "text/html")
    page = body.decode("utf-8", "replace")
    def meta(prop):
        m = re.search(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]+content=["\']([^"\']+)' % re.escape(prop), page, re.I) \
            or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']%s["\']' % re.escape(prop), page, re.I)
        return html.unescape(m.group(1)) if m else None
    img = meta("og:image")
    return {"title": meta("og:title"), "images": [absolute(img)] if img else [], "variants": [],
            "price": meta("product:price:amount") or meta("og:price:amount"), "source": "og:image"}


def to_card(src, out):
    from PIL import Image, ImageOps
    if re.match(r"https?://", src):
        data, ctype = fetch(src, "image/*")
        if "html" in ctype:
            sys.exit(f"ERROR {src} returned a web page, not an image")
        im = Image.open(io.BytesIO(data))
    else:
        im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        im = bg
    im = im.convert("RGB")
    # pad with the photo's own corner colour when it's light, so studio greys don't get a white frame
    w, h = im.size
    corners = [im.getpixel(p) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
    avg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    pad = avg if min(avg) > 215 else (255, 255, 255)
    im.thumbnail((720, 900), Image.LANCZOS)
    card = Image.new("RGB", (720, 900), pad)
    card.paste(im, ((720 - im.width) // 2, (900 - im.height) // 2))
    card.save(out, quality=86)
    print(f"saved {out} from {src}")


def main():
    ap = argparse.ArgumentParser(description="Get product details and photo")
    ap.add_argument("url", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--image", help="skip lookup: use this image url or file")
    ap.add_argument("--color", help="pick the image for this colour/variant (substring match)")
    ap.add_argument("--pick", type=int, help="use image number N from the printed list")
    a = ap.parse_args()

    if a.image:
        out = a.out or a.url
        if not out:
            sys.exit("give an output path")
        return to_card(a.image, out)
    if not a.url:
        sys.exit(__doc__)

    info = None
    try:
        info = shopify(a.url)
    except Exception:
        pass
    if not info:
        try:
            info = og(a.url)
        except Exception as e:
            sys.exit(f"ERROR could not read {a.url}: {e}. The store may block scripts: open the page in your "
                     "browser tool, copy the main product image URL, and run again with --image.")

    print(f"title:  {info.get('title')}" + (f"  ({info['vendor']})" if info.get("vendor") else ""))
    print(f"source: {info['source']}")
    if info.get("price"):
        print(f"price:  {info['price']}")
    for v in info["variants"]:
        print(f"  {'in stock ' if v['available'] else 'sold out '} {v['price'] or '':>8}  {v['title']}")
    for i, u in enumerate(info["images"]):
        print(f"  image {i}: {u}")

    if not a.out:
        return
    img = None
    if a.pick is not None:
        img = info["images"][a.pick]
    elif a.color:
        c = a.color.lower()
        img = next((v["image"] for v in info["variants"] if v["image"] and c in (v["title"] or "").lower()), None)
        img = img or next((u for u in info["images"] if c.replace(" ", "") in u.lower().replace("-", "").replace("_", "")), None)
        if not img:
            print(f"WARN no image matched colour {a.color!r}; using the first one. Check it, or pass --pick N.")
    img = img or (info["images"][0] if info["images"] else None)
    if not img:
        sys.exit("ERROR no product image found. Open the page in a browser tool and use --image.")
    to_card(img, a.out)


if __name__ == "__main__":
    main()
