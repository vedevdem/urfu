#!/usr/bin/env python3
"""Решение reverse100: флаг лежит в бинарнике открытым текстом.
Достаём все печатаемые строки (как утилита strings) и находим среди них флаг.
Запуск: python3 solve/solve.py [путь к бинарнику task]
"""
import re
import sys
from pathlib import Path

EXPECTED = "urfu{strings_reveal_secrets}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "task"


def strings(data, min_len=4):
    """Все последовательности печатаемых ASCII-символов длиной от min_len (аналог strings)."""
    return re.findall(rb"[ -~]{%d,}" % min_len, data)


def solve(path):
    data = Path(path).read_bytes()
    for s in strings(data):
        m = re.search(rb"urfu\{[^}]+\}", s)
        if m:
            return m.group(0).decode()
    raise SystemExit("флаг в строках не найден")


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
