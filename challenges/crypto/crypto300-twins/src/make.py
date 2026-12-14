#!/usr/bin/env python3
"""Генератор таски «Близнецы»: RSA-1024, где q — следующее простое после p.
Пишет files/output.txt (n, e, c). Простые ищем сами (тест Миллера — Рабина),
поэтому внешние библиотеки не нужны; зерно фиксировано — файл всегда одинаковый.
"""
import random
from pathlib import Path

FLAG = b"urfu{fermat_loves_close_primes}"
rng = random.Random(20261206)


def is_probable_prime(n, rounds=40):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        x = pow(rng.randrange(2, n - 1), d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def next_prime(x):
    x += 1
    while not is_probable_prime(x):
        x += 1
    return x


p = next_prime(rng.getrandbits(512) | (1 << 511))
q = next_prime(p)  # та самая ошибка: q — сосед p
n, e = p * q, 65537
c = pow(int.from_bytes(FLAG, "big"), e, n)

out = Path(__file__).resolve().parent.parent / "files" / "output.txt"
out.write_text(f"n = {n}\ne = {e}\nc = {c}\n", encoding="utf-8")
print(f"записано: {out}  (q - p = {q - p})")
