"""Contact sheet of the exported cast stills: python -m website.sheet out.jpg"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
fs = sorted(glob.glob("website/mockup/assets/cast/*-still.webp"))
cols, cw, ch = 6, 300, 250
sh = Image.new("RGB", (cols * cw, -(-len(fs) // cols) * ch), "#f3ead8")
d = ImageDraw.Draw(sh); font = ImageFont.truetype("assets/fonts/nunito-700-normal.ttf", 18)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGBA"); w, h = im.size; im.thumbnail((cw - 30, ch - 50))
    x, y = i % cols * cw, i // cols * ch
    sh.paste(im, (x + (cw - im.width) // 2, y + 8 + (ch - 50 - im.height) // 2), im)
    d.text((x + 10, y + ch - 30), f"{os.path.basename(f)[:-11]}  {w}x{h}", fill="#1e2a3a", font=font)
sh.save(sys.argv[1], quality=88)
