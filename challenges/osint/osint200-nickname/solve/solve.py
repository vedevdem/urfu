#!/usr/bin/env python3
"""Решение osint200: идём по цепочке ников, вычитывая каждый следующий ник из страниц.
форум: профиль kedr_fox -> подпись со старым ником
соцсеть: профиль по старому нику -> правило, как выглядит ник на кодохостинге
кодохостинг: профиль -> репозиторий notes -> флаг
Запуск: python3 solve/solve.py [адрес мини-интернета]
"""
import re
import sys
import urllib.request

EXPECTED = "urfu{username_pivoting_works}"
START_NICK = "kedr_fox"  # единственное, что дано в условии


def get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return r.read().decode()


def solve(base):
    base = base.rstrip("/")
    forum = get(f"{base}/forum/u/{START_NICK}/")
    old_nick = re.search(r"под ником ([\w.]+)", forum).group(1)
    print(f"форум: старый ник — {old_nick}", file=sys.stderr)

    social = get(f"{base}/social/{old_nick}/")
    if "вместо подчёркивания — точка" not in social:
        raise SystemExit("в соцсети не нашлось подсказки про кодохостинг")
    code_nick = old_nick.replace("_", ".")
    print(f"соцсеть: на кодохостинге ник — {code_nick}", file=sys.stderr)

    profile = get(f"{base}/code/{code_nick}/")
    notes = re.search(r"href='(notes/)'", profile).group(1)
    return re.search(r"urfu\{[^}]+\}", get(f"{base}/code/{code_nick}/{notes}")).group(0)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8202"
    flag = solve(base)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
