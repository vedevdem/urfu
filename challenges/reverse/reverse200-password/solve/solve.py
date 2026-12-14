#!/usr/bin/env python3
"""Решение reverse200: пароль в бинарнике хранится в преобразованном виде.
В массиве target лежит target[i] = password[i] ^ (0x13 + i). Инвертируем:
password[i] = target[i] ^ (0x13 + i). Флаг = urfu{<пароль>}; проверяем, запустив бинарник.
Запуск: python3 solve/solve.py [путь к бинарнику task]
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elf import symbol_bytes

EXPECTED = "urfu{x0r_1s_n0t_h4rd}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "task"


def solve(path):
    target = symbol_bytes(path, "target")  # массив из бинарника
    password = "".join(chr(b ^ (0x13 + i)) for i, b in enumerate(target))
    print(f"восстановленный пароль: {password}", file=sys.stderr)

    # подтверждаем, скормив пароль самому бинарнику
    try:
        out = subprocess.run([str(path)], input=password + "\n", capture_output=True,
                             text=True, timeout=10).stdout
        line = next((l for l in out.splitlines() if "urfu{" in l), "")
        if "urfu{" in line:
            return line[line.index("urfu{"):line.index("}", line.index("urfu{")) + 1]
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"бинарник не запустился ({exc}), собираю флаг из пароля", file=sys.stderr)
    return f"urfu{{{password}}}"


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
