#!/usr/bin/env python3
"""Post-process pages downloaded from the Gemini web app.

1. Remove the small Gemini sparkle mark the app stamps in the bottom-right
   corner (OpenCV Telea inpainting on an auto-detected mask).
2. Resize to the menu's native 1792x2400 (3:4) so every PDF page has the
   same size.

  python3 finalize_gemini_pages.py <downloaded.png> <slug> [<downloaded.png> <slug> ...]
Writes pages_output/<slug>.png and inspect_output/<slug>_wm_before/after.png
(100% crops of the corner) for review.
"""
import os
import sys

import cv2
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")
INSPECT = os.path.join(BASE, "inspect_output")
TARGET = (1792, 2400)


SHAPE = np.load(os.path.join(BASE, "wm_alpha_shape.npy"))  # 62x62, peak 1.0
Y0, X0 = 2185, 1601  # window origin on a 1752x2336 render (star centre 1631.5, 2215.5)


def remove_sparkle(img):
    """The Gemini sparkle is a white four-point star alpha-blended onto the
    page at a fixed spot: out = a*255 + (1-a)*page, with a = k*SHAPE.
    k varies per image, so estimate it from the star's lower half (always
    over plain green) and invert the blend. This restores whatever was
    underneath, including the gold border, instead of smearing it."""
    h, w = img.shape[:2]
    if (w, h) != (1752, 2336):
        return img, None
    n = SHAPE.shape[0]
    win = img[Y0:Y0 + n, X0:X0 + n].astype(np.float32)
    bg = img[Y0 + n + 15:Y0 + n + 35, X0 + 11:X0 + 51].reshape(-1, 3).astype(np.float32).mean(0)
    core = SHAPE[31:, :] > 0.9
    a_obs = ((win[31:] - bg) / (255 - bg)).mean(2)
    k = float(np.median(a_obs[core]))
    if k < 0.08:
        return img, None
    a = np.clip(k * SHAPE, 0, 0.95)[..., None]
    rec = (win - a * 255.0) / (1 - a)
    out = img.copy()
    out[Y0:Y0 + n, X0:X0 + n] = np.clip(rec, 0, 255).astype(np.uint8)
    # clean any faint residual outline at the anti-aliased edge
    edge = ((SHAPE > 0.03) & (SHAPE < 0.6)).astype(np.uint8) * 255
    edge = cv2.dilate(edge, np.ones((2, 2), np.uint8))
    m = np.zeros(img.shape[:2], np.uint8)
    m[Y0:Y0 + n, X0:X0 + n] = edge
    lap = cv2.inpaint(out, m, 2, cv2.INPAINT_TELEA)
    out = np.where(m[..., None] > 0, (0.5 * out + 0.5 * lap).astype(np.uint8), out)
    return out, (X0, Y0, n, n, round(k, 3))


def main():
    args = sys.argv[1:]
    os.makedirs(INSPECT, exist_ok=True)
    for src, slug in zip(args[::2], args[1::2]):
        img = cv2.imread(src, cv2.IMREAD_COLOR)
        out, box = remove_sparkle(img)
        if box is None:
            print(f"{slug}: no sparkle detected — left as is, CHECK MANUALLY")
        else:
            x, y, bw, bh, k = box
            cx, cy = x + bw // 2, y + bh // 2
            r = 160
            crop = lambda im: im[max(0, cy - r):cy + r, max(0, cx - r):cx + r]
            cv2.imwrite(os.path.join(INSPECT, f"{slug}_wm_before.png"), crop(img))
            cv2.imwrite(os.path.join(INSPECT, f"{slug}_wm_after.png"), crop(out))
            print(f"{slug}: sparkle removed (alpha {k})")
        out = cv2.resize(out, TARGET, interpolation=cv2.INTER_LANCZOS4)
        cv2.imwrite(os.path.join(PAGES, f"{slug}.png"), out)
        print(f"  -> pages_output/{slug}.png {TARGET}")


if __name__ == "__main__":
    main()
