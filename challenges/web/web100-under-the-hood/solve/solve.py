#!/usr/bin/env python3
"""Решение web100: три части флага лежат в исходниках страницы, robots.txt и app.js.
Скрипт скачивает их и собирает флаг.
Запуск: python3 solve/solve.py [базовый URL]
"""
import re
import sys
import urllib.request

EXPECTED = "urfu{inspect_the_page_source}"


def get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.read().decode()


def solve(base):
    base = base.rstrip("/")
    p1 = re.search(r"(urfu\{[^ ]*?)\s*-->", get(base + "/")).group(1)
    p2 = re.search(r":\s*(the_[^\s]+_)", get(base + "/robots.txt")).group(1)
    p3 = re.search(r'BUILD_TAG\s*=\s*"([^"]+)"', get(base + "/static/app.js")).group(1)
    return p1 + p2 + p3


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8101"
    flag = solve(base)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
