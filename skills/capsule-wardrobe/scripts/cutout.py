#!/usr/bin/env python3
"""Cut a garment out of a floor/bed photo onto white, as a 720x900 card.

Usage: python3 cutout.py <photo> <out.jpg> [options]

  --bg-sample EDGE   edge(s) that are pure floor: top,bottom,left,right (default: all four)
  --keep X,Y         a point inside the garment, as fractions 0-1 of width,height (repeatable)
  --drop X,Y         a point that is definitely floor (repeatable)
  --box X1,Y1,X2,Y2  crop to this box first (fractions 0-1); use when feet, furniture or other clothes are in the photo
  --smooth N         0-3, soften wrinkles (default 0)
  --debug PREFIX     also write PREFIX_mask.png so you can see what was kept

Needs: pip install opencv-python-headless numpy pillow
How it works: models the floor from the edge pixels, marks pixels far from that colour as garment,
refines with GrabCut, keeps the biggest piece, fills holes that don't touch the frame, feathers the edge.
"""
import argparse, sys
import numpy as np
import cv2

MAX_SIDE = 1400
L_WEIGHTS = (0.3, 1.0)


def floor_distance(base, edges, b, lw):
    """Distance of every pixel from the floor colours learned on the given edges, and the cut-off."""
    lab = base.copy()
    lab[..., 0] *= lw
    h, w = lab.shape[:2]
    strips = {"top": lab[:b], "bottom": lab[-b:], "left": lab[:, :b], "right": lab[:, -b:]}
    samples = np.concatenate([strips[e].reshape(-1, 3) for e in edges])
    k = 5
    _, labels, centers = cv2.kmeans(samples, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
    # Floor is most of the edge. Colours on only a small share of it (a foot, a chair leg,
    # a sleeve touching the edge) are not floor, so leave them out of the model.
    share = np.bincount(labels.ravel(), minlength=k) / len(labels)
    major = share >= 0.12
    # A minor colour close to the main floor colours (a sunlit or shaded patch) is still floor.
    near = np.array([np.min(np.linalg.norm(centers[major] - c, axis=1)) < 25 for c in centers])
    keep = major | near
    centers, floor_samples = centers[keep], samples[np.isin(labels.ravel(), np.where(keep)[0])]
    dmin = lambda X: np.min(np.stack([np.linalg.norm(X - c, axis=1) for c in centers]), axis=0)
    dist = dmin(lab.reshape(-1, 3)).reshape(h, w)
    thr = max(12.0, float(np.percentile(dmin(floor_samples), 98)) * 1.6)
    return dist, thr


def pts(vals):
    out = []
    for v in vals or []:
        x, y = (float(t) for t in v.split(","))
        out.append((x, y))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--bg-sample", default="top,bottom,left,right")
    ap.add_argument("--keep", action="append"); ap.add_argument("--drop", action="append")
    ap.add_argument("--box"); ap.add_argument("--smooth", type=int, default=0)
    ap.add_argument("--debug")
    a = ap.parse_args()

    img = cv2.imread(a.src, cv2.IMREAD_COLOR)
    if img is None:
        sys.exit(f"ERROR can't read {a.src} (HEIC? convert it to jpg first)")
    s = MAX_SIDE / max(img.shape[:2])
    if s < 1:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    if a.box:
        # Crop first: the box edges become the floor sample, so things at the photo's edges
        # (feet, furniture, other clothes) can't teach it the wrong floor colour.
        x1, y1, x2, y2 = (float(t) for t in a.box.split(","))
        H, W = img.shape[:2]
        img = img[int(y1 * H):int(y2 * H), int(x1 * W):int(x2 * W)]
        # --keep / --drop stay relative to the full photo
        remap = lambda P: [((x - x1) / (x2 - x1), (y - y1) / (y2 - y1)) for x, y in P]
    else:
        remap = lambda P: P
    h, w = img.shape[:2]
    b = max(6, int(min(h, w) * 0.03))  # border strip width

    # 1. floor colour model from the chosen edges, in Lab
    edges = [e.strip() for e in a.bg_sample.split(",") if e.strip() in ("top", "bottom", "left", "right")]
    if not edges:
        sys.exit("ERROR --bg-sample needs top/bottom/left/right")
    base = cv2.cvtColor(cv2.GaussianBlur(img, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
    # Sunlight and shadow change brightness far more than colour, so brightness counts for less.
    # A dark garment on a lighter floor of the same colour differs only in brightness: if the
    # first pass can't tell the garment from the floor, count brightness fully. With --keep
    # points that means some of them look like floor; without, that almost nothing stands out.
    keeps = [(min(h - 1, int(y * h)), min(w - 1, int(x * w))) for x, y in remap(pts(a.keep))]
    for lw in L_WEIGHTS:
        dist, thr = floor_distance(base, edges, b, lw)
        if keeps:
            if np.mean([dist[p] > thr for p in keeps]) >= 0.8:
                break
        elif (dist > thr).mean() >= 0.05:
            break

    # 2. GrabCut seeds
    mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    mask[dist > thr] = cv2.GC_PR_FGD
    mask[dist > thr * 2.2] = cv2.GC_FGD
    for e in edges:
        if e == "top": mask[:b] = cv2.GC_BGD
        if e == "bottom": mask[-b:] = cv2.GC_BGD
        if e == "left": mask[:, :b] = cv2.GC_BGD
        if e == "right": mask[:, -b:] = cv2.GC_BGD
    r = max(8, int(min(h, w) * 0.02))
    for x, y in remap(pts(a.keep)):
        cv2.circle(mask, (int(x * w), int(y * h)), r, cv2.GC_FGD, -1)
    for x, y in remap(pts(a.drop)):
        cv2.circle(mask, (int(x * w), int(y * h)), r, cv2.GC_BGD, -1)
    if not np.any((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)):
        sys.exit("ERROR found nothing that differs from the floor. Try --keep X,Y on the garment.")

    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    # 3. clean: open, keep the largest piece (plus any piece containing a --keep point), fill inner holes
    # Opening scaled to the photo removes thin attached lines like floor seams and grout.
    ko = max(5, int(min(h, w) * 0.012)) | 1
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ko, ko)))
    n, lbl, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    if n <= 1:
        sys.exit("ERROR nothing left after cleanup. Try --keep or --box.")
    keep_ids = {1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))}
    for x, y in remap(pts(a.keep)):
        keep_ids.add(int(lbl[min(h - 1, int(y * h)), min(w - 1, int(x * w))]))
    keep_ids.discard(0)
    fg = np.isin(lbl, list(keep_ids)).astype(np.uint8) * 255
    inv = cv2.bitwise_not(fg)
    n, lbl, stats, _ = cv2.connectedComponentsWithStats(inv, 8)
    for i in range(1, n):
        x, y, ww, hh, area = stats[i]
        touches = x == 0 or y == 0 or x + ww >= w or y + hh >= h
        if not touches and area < 0.04 * h * w:  # small enclosed gap = hole in the garment, not floor
            fg[lbl == i] = 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    if a.debug:
        cv2.imwrite(a.debug + "_mask.png", fg)

    # 4. optional wrinkle smoothing, inside the garment only
    out = img.copy()
    if a.smooth > 0:
        sm = cv2.edgePreservingFilter(img, flags=cv2.RECURS_FILTER, sigma_s=25 * a.smooth, sigma_r=0.12 + 0.08 * a.smooth)
        m3 = (fg[..., None] > 0)
        out = np.where(m3, sm, img)

    # 5. composite on white with a soft edge, crop, pad to 4:5, resize
    alpha = cv2.GaussianBlur(fg, (0, 0), 1.2).astype(np.float32)[..., None] / 255.0
    comp = (out.astype(np.float32) * alpha + 255 * (1 - alpha)).astype(np.uint8)
    ys, xs = np.where(fg > 0)
    x1, x2, y1, y2 = xs.min(), xs.max(), ys.min(), ys.max()
    comp = comp[y1:y2 + 1, x1:x2 + 1]
    ch, cw = comp.shape[:2]
    margin = 0.07
    tw = max(cw, int(ch * 0.8)) * (1 + 2 * margin)
    th = tw / 0.8
    if th < ch * (1 + 2 * margin):
        th = ch * (1 + 2 * margin); tw = th * 0.8
    tw, th = int(tw), int(th)
    canvas = np.full((th, tw, 3), 255, np.uint8)
    ox, oy = (tw - cw) // 2, (th - ch) // 2
    canvas[oy:oy + ch, ox:ox + cw] = comp
    card = cv2.resize(canvas, (720, 900), interpolation=cv2.INTER_AREA)
    cv2.imwrite(a.out, card, [cv2.IMWRITE_JPEG_QUALITY, 88])
    cover = fg.mean() / 255
    print(f"saved {a.out}  (garment covers {cover:.0%} of the photo)")
    if cover < 0.08 or cover > 0.85:
        print("WARN that looks wrong - check the result; try --bg-sample, --keep or --box")


if __name__ == "__main__":
    main()
