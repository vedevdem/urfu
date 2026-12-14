#!/usr/bin/env python3
"""Генератор таски «Битый файл»: PNG с флагом на картинке и в комментарии (чанк zTXt),
у которого затёрта сигнатура — первые 8 байт заменены нулями.
Нужен Pillow (pip install pillow) и шрифт DejaVu (fonts-dejavu-core).
"""
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from PIL.PngImagePlugin import PngInfo

FLAG = "urfu{magic_bytes_matter}"
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

img = Image.new("RGB", (900, 320), "#f4f1ea")
d = ImageDraw.Draw(img)
big = ImageFont.truetype(FONT_DIR + "DejaVuSansMono-Bold.ttf", 44)
small = ImageFont.truetype(FONT_DIR + "DejaVuSansMono.ttf", 22)
d.text((40, 40), "ВЕЩДОК № 17 · флешка из аудитории Р-441", font=small, fill="#555555")
d.rectangle((30, 110, 870, 220), outline="#b22222", width=4)
d.text((60, 140), FLAG, font=big, fill="#111111")
d.text((40, 260), "Если ты это читаешь — файл починен.", font=small, fill="#555555")

meta = PngInfo()
meta.add_text("Comment", FLAG, zip=True)  # zip=True -> сжатый чанк zTXt
buf = BytesIO()
img.save(buf, "PNG", pnginfo=meta)

data = b"\x00" * 8 + buf.getvalue()[8:]  # затираем сигнатуру PNG (89 50 4E 47 0D 0A 1A 0A)
out = Path(__file__).resolve().parent.parent / "files" / "evidence.png"
out.parent.mkdir(exist_ok=True)
out.write_bytes(data)
print(f"записано: {out}")
