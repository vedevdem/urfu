#!/usr/bin/env python3
"""Решение forensics100: у PNG затёрта сигнатура. Восстанавливаем первые 8 байт,
разбираем чанки PNG и читаем комментарий (zTXt) — в нём флаг (он же нарисован на картинке).
Починенный файл сохраняется во временную папку — его можно открыть и увидеть флаг глазами.
Запуск: python3 solve/solve.py [путь к evidence.png]
"""
import struct
import sys
import tempfile
import zlib
from pathlib import Path

EXPECTED = "urfu{magic_bytes_matter}"
PNG_SIG = b"\x89PNG\r\n\x1a\n"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "evidence.png"


def chunks(data):
    """Разбирает PNG на чанки: [длина 4 байта][тип 4 байта][данные][CRC 4 байта]."""
    if data[:8] != PNG_SIG:
        raise ValueError(f"неверная сигнатура: {data[:8].hex(' ')}")
    pos = 8
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        if zlib.crc32(ctype + body) != crc:
            raise ValueError(f"битый CRC у чанка {ctype!r}")
        yield ctype.decode(), body
        pos += 12 + length


def solve(path):
    data = Path(path).read_bytes()
    try:
        list(chunks(data))
    except ValueError as exc:
        print(f"файл как есть не разбирается: {exc}", file=sys.stderr)

    fixed = PNG_SIG + data[8:]  # возвращаем настоящую сигнатуру PNG
    out = Path(tempfile.gettempdir()) / "evidence_fixed.png"
    out.write_bytes(fixed)
    print(f"починенный файл: {out}", file=sys.stderr)

    for ctype, body in chunks(fixed):
        print(f"чанк {ctype}, {len(body)} байт", file=sys.stderr)
        if ctype == "zTXt":
            keyword, rest = body.split(b"\x00", 1)  # rest[0] — метод сжатия (0 = zlib)
            if keyword == b"Comment":
                return zlib.decompress(rest[1:]).decode()
    raise SystemExit("комментарий с флагом не найден")


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
