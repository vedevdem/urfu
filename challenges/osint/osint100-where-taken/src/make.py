#!/usr/bin/env python3
"""Генератор таски «Где снято?»: из одной таблицы мест собирает
1) files/photo.jpg — снимок без примет, но с EXIF-геометкой одного из мест;
2) site/ — путеводитель по вымышленному Кедрограду: места, координаты и коды.
Флаг — код того места, где сделан снимок. Нужны Pillow и piexif (pip install pillow piexif).
"""
import random
from html import escape
from pathlib import Path

import piexif
from PIL import Image, ImageDraw

SRC = Path(__file__).resolve().parent
TASK = SRC.parent
TARGET = "water-tower"
PLACES = [
    ("water-tower", "Водонапорная башня", 59.6012, 60.5523, "urfu{water_tower_1931}",
     "Кирпичная башня 1931 года — самое высокое здание старого Кедрограда. "
     "Во дворе у её подножия стоят скамейки, зимой здесь заливают каток."),
    ("cedar-square", "Кедровый сквер", 59.5987, 60.5611, "urfu{cedar_square_1952}",
     "Сквер, высаженный в 1952 году. Летом — фонтан, зимой — ледовые фигуры."),
    ("old-station", "Старый вокзал", 59.6105, 60.5398, "urfu{old_station_1907}",
     "Деревянный вокзал 1907 года, теперь в нём музей узкоколейной дороги."),
    ("river-walk", "Набережная Кедровки", 59.5941, 60.5487, "urfu{river_walk_1983}",
     "Набережная вдоль реки Кедровки, любимое место для прогулок."),
    ("north-ray", "Дом культуры «Северный луч»", 59.6033, 60.5712, "urfu{north_ray_hall_1964}",
     "Дом культуры с мозаикой на фасаде, открыт в 1964 году."),
    ("skier", "Памятник лыжнику", 59.6078, 60.5555, "urfu{skier_monument_1976}",
     "Памятник в честь первой городской лыжной гонки 1976 года."),
]
STYLE = ("body{font-family:sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#222}"
         "table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}"
         "code{background:#f2f2f2;padding:2px 6px}footer{margin-top:40px;color:#888;font-size:14px}")
FOOT = "<footer>Учебный сайт стенда. Город и места вымышлены.</footer>"


def page(title, body):
    return (f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><title>{escape(title)}</title>"
            f"<style>{STYLE}</style></head><body>{body}{FOOT}</body></html>\n")


def dms(value):
    """Десятичные градусы -> градусы, минуты, секунды в виде дробей EXIF."""
    d = int(value)
    m = int((value - d) * 60)
    s = round(((value - d) * 60 - m) * 60 * 100)
    return ((d, 1), (m, 1), (s, 100))


# --- сайт-путеводитель ---
site = SRC / "site"
(site / "places").mkdir(parents=True, exist_ok=True)
rows = "".join(f"<tr><td><a href='places/{slug}.html'>{escape(name)}</a></td><td>{lat:.4f}</td><td>{lon:.4f}</td></tr>"
               for slug, name, lat, lon, _, _ in PLACES)
(site / "index.html").write_text(page("Путеводитель по Кедрограду", (
    "<h1>Путеводитель по Кедрограду</h1>"
    "<p>Достопримечательности города для туристического квеста «Знаю Кедроград». "
    "Координаты — в десятичных градусах (северная широта, восточная долгота).</p>"
    f"<table><tr><th>Место</th><th>Широта</th><th>Долгота</th></tr>{rows}</table>")), encoding="utf-8")
for slug, name, lat, lon, code, about in PLACES:
    (site / "places" / f"{slug}.html").write_text(page(name, (
        f"<p><a href='../index.html'>← все места</a></p><h1>{escape(name)}</h1><p>{escape(about)}</p>"
        f"<p>Координаты: {lat:.4f}, {lon:.4f}</p>"
        f"<p>Код места для квеста: <code>{code}</code></p>")), encoding="utf-8")

# --- снимок без примет: двор, скамейка, фонарь, снег ---
random.seed(31)
img = Image.new("RGB", (1200, 800), "#c9d6e3")
d = ImageDraw.Draw(img)
d.rectangle((0, 460, 1200, 800), fill="#f2f4f7")
for x in range(0, 1200, 170):
    h = random.randint(140, 260)
    d.rectangle((x, 460 - h, x + 150, 460), fill="#8d9db0")
    for wy in range(470 - h, 440, 34):
        for wx in range(x + 14, x + 140, 30):
            d.rectangle((wx, wy, wx + 14, wy + 18), fill="#f3d27a" if random.random() < 0.35 else "#6f7f92")
for tx in (90, 980, 1110):
    d.polygon([(tx, 600), (tx - 55, 690), (tx + 55, 690)], fill="#2f4f3f")
    d.polygon([(tx, 560), (tx - 40, 630), (tx + 40, 630)], fill="#2f4f3f")
d.rectangle((470, 610, 730, 628), fill="#5b3a29")
d.rectangle((470, 580, 730, 594), fill="#5b3a29")
d.rectangle((485, 628, 497, 670), fill="#3b2a20")
d.rectangle((703, 628, 715, 670), fill="#3b2a20")
d.rectangle((842, 420, 852, 700), fill="#3a3a3a")
d.ellipse((826, 400, 868, 432), fill="#fff3c4")
for _ in range(400):
    x, y = random.randint(0, 1199), random.randint(0, 799)
    d.ellipse((x, y, x + 3, y + 3), fill="#ffffff")

slug, name, lat, lon, code, _ = next(p for p in PLACES if p[0] == TARGET)
exif = piexif.dump({
    "0th": {piexif.ImageIFD.Make: b"Xiaomi", piexif.ImageIFD.Model: b"Redmi Note 13"},
    "Exif": {piexif.ExifIFD.DateTimeOriginal: b"2026:11:28 14:22:05"},
    "GPS": {piexif.GPSIFD.GPSLatitudeRef: b"N", piexif.GPSIFD.GPSLatitude: dms(lat),
            piexif.GPSIFD.GPSLongitudeRef: b"E", piexif.GPSIFD.GPSLongitude: dms(lon)},
})
out = TASK / "files" / "photo.jpg"
out.parent.mkdir(exist_ok=True)
img.save(out, "JPEG", quality=88, exif=exif)
print(f"записано: {out} (геометка: {name}, {lat}, {lon}); сайт: {site}")
