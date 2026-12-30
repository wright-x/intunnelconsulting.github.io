#!/usr/bin/env python3
"""Paste the scannable Google-listing QR into the blank cream square on the
intro page (pages_output/intro.png). The QR is generated with `qrcode`, never
drawn by the image model, so it always scans."""
import cv2, numpy as np, qrcode
from PIL import Image

URL = "https://share.google/KVyKsfm3wr3vNwkn8"
P = "pages_output/intro.png"
# run on the freshly finalized page (blank square), before any QR is pasted
im = Image.open(P).convert("RGB")
a = np.asarray(im).astype(int)
# cream = bright, low saturation
mask = ((a.sum(2) > 640) & (a.max(2) - a.min(2) < 40)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
x, y, w, h = st[i, :4]
print("cream square", x, y, w, h)
assert w > 200 and abs(w - h) < 0.12 * w, "square not found"
pad = int(w * 0.07)
side = min(w, h) - 2 * pad
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=0)
q.add_data(URL); q.make(fit=True)
bg = tuple(int(v) for v in np.median(a[y + h // 2 - 5:y + h // 2 + 5, x + 10:x + 20].reshape(-1, 3), 0))
qr = q.make_image(fill_color=(14, 52, 38), back_color=bg).convert("RGB").resize((side, side), Image.NEAREST)
im.paste(qr, (x + (w - side) // 2, y + (h - side) // 2))
im.save(P)
c = im.crop((x - 100, y - 100, x + w + 100, y + h + 100)); c = c.resize((c.width // 2, c.height // 2))
dec = cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(np.asarray(c), cv2.COLOR_RGB2BGR))[0]
print("decoded at half size:", dec)
assert dec == URL
