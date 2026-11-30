#!/usr/bin/env python3
"""Caption/sticker safe-zone check (read-only; changes no video).
Shades the screen areas that YouTube Shorts, Instagram Reels and TikTok app buttons and captions usually cover, on top of preview stills,
so we can see if any text sits under them. The zones are an APPROXIMATE union from third-party creator guides (not official specs).
  python3 tools/safezone.py build/story_005/stills/*.png -o output/safezone_sheet.png"""
import argparse
from PIL import Image, ImageDraw

W, H = 1080, 1920
ZONES = {  # (x0, y0, x1, y1) in 1080x1920 pixels
    "top bar": (0, 0, W, 210),
    "bottom caption/username/music": (0, 1500, W, H),
    "right action buttons": (930, 760, W, 1500),
}

def shade(img):
    img = img.convert("RGB").resize((W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for x0, y0, x1, y1 in ZONES.values():
        d.rectangle([x0, y0, x1, y1], fill=(255, 0, 60, 90), outline=(255, 0, 60, 255), width=6)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stills", nargs="+"); ap.add_argument("-o", required=True); ap.add_argument("--cols", type=int, default=8)
    a = ap.parse_args()
    tw, th = 270, 480
    rows = (len(a.stills) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (tw * min(a.cols, len(a.stills)), th * rows), (20, 20, 30))
    for i, p in enumerate(sorted(a.stills)):
        sheet.paste(shade(Image.open(p)).resize((tw, th)), ((i % a.cols) * tw, (i // a.cols) * th))
    sheet.save(a.o)
    print("wrote", a.o)
