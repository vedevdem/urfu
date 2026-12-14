#!/usr/bin/env python3
"""Решение «Повторяющегося ключа»: атака по известному открытому тексту (known-plaintext).
Первые 5 байт флага известны — «urfu{». XOR их с первыми 5 байтами шифротекста даёт ключ.
Запуск: python3 solve/solve.py [путь к cipher.txt]
"""
import sys
from itertools import cycle
from pathlib import Path

EXPECTED = "urfu{known_plaintext_breaks_xor}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "cipher.txt"
KNOWN = b"urfu{"


def xor(data, key):
    return bytes(b ^ k for b, k in zip(data, cycle(key)))


def solve(path):
    cipher = bytes.fromhex(Path(path).read_text(encoding="utf-8").strip())
    key = xor(cipher[:len(KNOWN)], KNOWN)   # C ⊕ P = K
    print(f"ключ: {key!r}", file=sys.stderr)
    return xor(cipher, key).decode()


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
