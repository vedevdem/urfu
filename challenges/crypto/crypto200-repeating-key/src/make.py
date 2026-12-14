#!/usr/bin/env python3
"""Генератор таски «Повторяющийся ключ»: XOR флага с 5-байтным ключом -> files/cipher.txt"""
from itertools import cycle
from pathlib import Path

FLAG = b"urfu{known_plaintext_breaks_xor}"
KEY = b"ekb26"  # 5 байт; участник восстанавливает его по известному началу «urfu{»

cipher = bytes(b ^ k for b, k in zip(FLAG, cycle(KEY)))
out = Path(__file__).resolve().parent.parent / "files" / "cipher.txt"
out.write_text(cipher.hex() + "\n", encoding="utf-8")
print(f"записано: {out}")
