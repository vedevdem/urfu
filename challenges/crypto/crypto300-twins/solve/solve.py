#!/usr/bin/env python3
"""Решение «Близнецов»: факторизация методом Ферма, затем обычная расшифровка RSA.
Если p ≈ q, то n = a² − b², где a = (p + q) / 2 чуть больше √n, а b = (q − p) / 2 мало.
Запуск: python3 solve/solve.py [путь к output.txt]
"""
import math
import re
import sys
from pathlib import Path

EXPECTED = "urfu{fermat_loves_close_primes}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "output.txt"


def fermat(n):
    a = math.isqrt(n)
    if a * a < n:
        a += 1
    while True:
        b2 = a * a - n
        b = math.isqrt(b2)
        if b * b == b2:          # нашли a² − n = b²
            return a - b, a + b
        a += 1


def solve(path):
    values = dict(re.findall(r"(\w+)\s*=\s*(\d+)", Path(path).read_text(encoding="utf-8")))
    n, e, c = (int(values[k]) for k in ("n", "e", "c"))
    p, q = fermat(n)
    d = pow(e, -1, (p - 1) * (q - 1))   # закрытая экспонента
    m = pow(c, d, n)
    return m.to_bytes((m.bit_length() + 7) // 8, "big").decode()


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
