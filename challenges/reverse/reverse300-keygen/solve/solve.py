#!/usr/bin/env python3
"""Решение reverse300: keygen. Из дизассемблера видно три условия проверки серийного номера:
num % 1337 == 1301, num % 9973 == 4996, сумма цифр == 23. Подбираем 6-значный серийник,
удовлетворяющий им, и скармливаем программе — она декодирует и печатает флаг.
Запуск: python3 solve/solve.py [путь к бинарнику task]
"""
import subprocess
import sys
from pathlib import Path

EXPECTED = "urfu{keygen_crt_solver}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "task"


def keygen():
    for num in range(100000, 1000000):  # 6-значные числа
        if num % 1337 == 1301 and num % 9973 == 4996 and sum(map(int, str(num))) == 23:
            return str(num)
    raise SystemExit("серийный номер не найден")


def solve(path):
    serial = keygen()
    print(f"подобранный серийник: {serial}", file=sys.stderr)
    out = subprocess.run([str(path)], input=serial + "\n", capture_output=True,
                         text=True, timeout=10).stdout
    line = next((l for l in out.splitlines() if "urfu{" in l), "")
    if "urfu{" not in line:
        raise SystemExit("программа не приняла серийник")
    return line[line.index("urfu{"):line.index("}", line.index("urfu{")) + 1]


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
