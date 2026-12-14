#!/usr/bin/env python3
"""Решение osint100: читаем EXIF фотографии без сторонних библиотек,
достаём GPS-координаты, находим ближайшее место в путеводителе и берём его код.
Запуск: python3 solve/solve.py [адрес путеводителя] [путь к photo.jpg]
"""
import math
import re
import struct
import sys
import urllib.request
from pathlib import Path

EXPECTED = "urfu{water_tower_1931}"
DEFAULT_PHOTO = Path(__file__).resolve().parent.parent / "files" / "photo.jpg"


def exif_gps(path):
    """JPEG -> блок APP1 «Exif» -> структура TIFF -> раздел GPS -> широта и долгота."""
    data = Path(path).read_bytes()
    pos, tiff = 2, None
    while pos < len(data) and tiff is None:
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker == 0xE1 and data[pos + 4:pos + 10] == b"Exif\x00\x00":
            tiff = data[pos + 10:pos + 2 + length]
        pos += 2 + length
    e = "<" if tiff[:2] == b"II" else ">"

    def ifd(offset):
        count = struct.unpack(e + "H", tiff[offset:offset + 2])[0]
        tags = {}
        for i in range(count):
            at = offset + 2 + 12 * i
            tag, _, cnt, val = struct.unpack(e + "HHII", tiff[at:at + 12])
            tags[tag] = (cnt, val, at + 8)
        return tags

    def text(entry):
        cnt, val, inline = entry
        raw = tiff[inline:inline + cnt] if cnt <= 4 else tiff[val:val + cnt]
        return raw.split(b"\x00")[0].decode()

    def degrees(entry):
        cnt, val, _ = entry
        d, m, s = (a / b for a, b in (struct.unpack(e + "II", tiff[val + 8 * i:val + 8 * i + 8]) for i in range(3)))
        return d + m / 60 + s / 3600

    gps = ifd(ifd(struct.unpack(e + "I", tiff[4:8])[0])[0x8825][1])  # тег 0x8825 — GPSInfo
    lat = degrees(gps[2]) * (1 if text(gps[1]) == "N" else -1)
    lon = degrees(gps[4]) * (1 if text(gps[3]) == "E" else -1)
    return lat, lon


def get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.read().decode()


def solve(base, photo):
    lat, lon = exif_gps(photo)
    print(f"EXIF GPS: {lat:.4f}, {lon:.4f}", file=sys.stderr)
    base = base.rstrip("/")
    places = re.findall(r"<a href='(places/[^']+)'>([^<]+)</a></td><td>([\d.]+)</td><td>([\d.]+)</td>", get(base + "/"))
    link, name, *_ = min(places, key=lambda p: math.dist((lat, lon), (float(p[2]), float(p[3]))))
    print(f"ближайшее место: {name}", file=sys.stderr)
    return re.search(r"urfu\{[^}]+\}", get(f"{base}/{link}")).group(0)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8201"
    photo = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_PHOTO
    flag = solve(base, photo)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
