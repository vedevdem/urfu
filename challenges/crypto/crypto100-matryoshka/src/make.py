#!/usr/bin/env python3
"""Генератор таски «Матрёшка»: флаг -> ROT13 -> hex -> Base64 -> files/matryoshka.txt"""
import base64
import codecs
from pathlib import Path

FLAG = "urfu{encoding_is_not_encryption}"

layer1 = codecs.encode(FLAG, "rot13")              # сдвиг букв на 13
layer2 = layer1.encode().hex()                     # байты -> шестнадцатеричная строка
layer3 = base64.b64encode(layer2.encode()).decode()  # -> Base64

out = Path(__file__).resolve().parent.parent / "files" / "matryoshka.txt"
out.parent.mkdir(exist_ok=True)
out.write_text(layer3 + "\n", encoding="utf-8")
print(f"записано: {out}")
