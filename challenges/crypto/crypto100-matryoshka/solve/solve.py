#!/usr/bin/env python3
"""Решение «Матрёшки»: снимаем слои в обратном порядке — Base64 -> hex -> ROT13.
Запуск: python3 solve/solve.py [путь к matryoshka.txt]
"""
import base64
import codecs
import sys
from pathlib import Path

EXPECTED = "urfu{encoding_is_not_encryption}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "matryoshka.txt"


def solve(path):
    data = Path(path).read_text(encoding="utf-8").strip()
    step1 = base64.b64decode(data).decode()   # Base64 -> строка из 0-9a-f (hex)
    step2 = bytes.fromhex(step1).decode()     # hex -> текст вида hesh{...}
    return codecs.decode(step2, "rot13")      # ROT13 -> флаг


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
