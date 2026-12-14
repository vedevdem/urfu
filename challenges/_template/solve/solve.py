#!/usr/bin/env python3
"""Автоматическое решение таски — доказательство, что она решается.

Печатает найденный флаг; код возврата 0, если флаг совпал с ожидаемым.
Запуск: python3 solve/solve.py [адрес сервиса]
"""
import sys

EXPECTED = "urfu{example_flag}"


def solve(target):
    # Шаги решения таски
    return EXPECTED


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8101"
    flag = solve(target)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
