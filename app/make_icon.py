#!/usr/bin/env python3
"""Disegna l'icona dell'app (corona d'oro) -> icon.png (AppImage) e icon.ico (Windows). Serve Pillow."""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1024
img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((40, 40, S - 40, S - 40), radius=200, fill='#15201e')
gold, dark = '#eac54f', '#a8851f'
base_top, base_bot = 640, 760
# punte della corona
pts = [(220, base_top), (180, 330), (360, 500), (512, 250), (664, 500), (844, 330), (804, base_top)]
d.polygon(pts, fill=gold)
d.rectangle((220, base_top, 804, base_bot), fill=gold)
d.rectangle((220, base_top - 6, 804, base_top + 34), fill=dark)
for x, y in ((180, 330), (512, 250), (844, 330)):
    d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=gold)
for x in (340, 512, 684):
    d.ellipse((x - 34, 690 - 34 + 6, x + 34, 690 + 34 + 6), fill='#5cbcb2')
img = img.resize((256, 256), Image.LANCZOS)
img.save(os.path.join(HERE, 'icon.png'))
img.save(os.path.join(HERE, 'icon.ico'), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print('icon.png, icon.ico')
