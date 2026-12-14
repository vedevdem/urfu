#!/usr/bin/env python3
"""Решение forensics300: разбираем файловую систему FAT вручную, без сторонних библиотек.
1) по загрузочному сектору находим таблицу FAT, корневой каталог и область данных;
2) читаем .bash_history и достаём пароль из команды zip -P;
3) в каталоге docs находим запись, помеченную как удалённая (первый байт 0xE5);
4) цепочка кластеров в FAT стёрта, но данные на месте — читаем их подряд с первого кластера;
5) открываем восстановленный архив паролем и читаем флаг.
Запуск: python3 solve/solve.py [путь к usb.img]
"""
import io
import re
import struct
import sys
import zipfile
from pathlib import Path

EXPECTED = "urfu{deleted_is_not_gone}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "usb.img"


class Fat:
    def __init__(self, data):
        self.d = data
        (self.bps, self.spc, reserved, nfats, root_entries,
         total16, _, spf) = struct.unpack("<HBHBHHBH", data[11:24])
        total = total16 or struct.unpack("<I", data[32:36])[0]
        self.root_off = (reserved + nfats * spf) * self.bps
        self.root_size = root_entries * 32
        self.data_off = self.root_off + self.root_size
        self.csize = self.bps * self.spc
        self.fat12 = (total * self.bps - self.data_off) // self.csize < 4085
        self.fat = data[reserved * self.bps:(reserved + spf) * self.bps]

    def next_cluster(self, c):
        if self.fat12:  # 12-битные записи: по полтора байта на кластер
            v = struct.unpack("<H", self.fat[c + c // 2:c + c // 2 + 2])[0]
            v = v >> 4 if c & 1 else v & 0x0FFF
            return None if v >= 0xFF8 else v
        v = struct.unpack("<H", self.fat[c * 2:c * 2 + 2])[0]
        return None if v >= 0xFFF8 else v

    def cluster(self, c, length=None):
        off = self.data_off + (c - 2) * self.csize
        return self.d[off:off + (length or self.csize)]

    def chain(self, c):
        """Живой файл или каталог — идём по цепочке кластеров в таблице FAT."""
        out = b""
        while c and c >= 2:
            out += self.cluster(c)
            c = self.next_cluster(c)
        return out

    def root(self):
        return self.d[self.root_off:self.root_off + self.root_size]


def short_name(e):
    """Имя в формате 8.3; байт 12 хранит признаки «имя/расширение строчными»."""
    base, ext = e[0:8].decode("latin-1").rstrip(), e[8:11].decode("latin-1").rstrip()
    if e[12] & 0x08:
        base = base.lower()
    if e[12] & 0x10:
        ext = ext.lower()
    return base + ("." + ext if ext else "")


def entries(raw):
    """Записи каталога FAT по 32 байта; длинные имена (LFN) собираем из кусков."""
    lfn = []
    for i in range(0, len(raw), 32):
        e = raw[i:i + 32]
        if e[0] == 0x00:
            break
        if e[11] == 0x0F:  # кусок длинного имени в UTF-16
            part = (e[1:11] + e[14:26] + e[28:32]).decode("utf-16-le", "ignore")
            lfn.append(part.split("\x00")[0].replace("￿", ""))
            continue
        if e[11] & 0x08:  # метка тома — не файл
            lfn = []
            continue
        name = "".join(reversed(lfn)) or short_name(e)
        lfn = []
        yield {"name": name, "deleted": e[0] == 0xE5, "dir": bool(e[11] & 0x10),
               "cluster": struct.unpack("<H", e[26:28])[0], "size": struct.unpack("<I", e[28:32])[0]}


def solve(path):
    fat = Fat(Path(path).read_bytes())
    root = list(entries(fat.root()))
    for e in root:
        print(f"/{e['name']}{' (удалён)' if e['deleted'] else ''}", file=sys.stderr)

    hist = next(e for e in root if e["name"] == ".bash_history" and not e["deleted"])
    history = fat.chain(hist["cluster"])[:hist["size"]].decode("utf-8")
    password = re.search(r"zip -P '([^']+)'", history).group(1)
    print(f"пароль из .bash_history: {password}", file=sys.stderr)

    docs = next(e for e in root if e["name"] == "docs" and e["dir"])
    for e in entries(fat.chain(docs["cluster"])):
        if e["name"] in (".", ".."):
            continue
        print(f"/docs/{e['name']}{' (удалён)' if e['deleted'] else ''}", file=sys.stderr)
        if e["deleted"] and e["name"].endswith(".zip"):
            archive = fat.cluster(e["cluster"], e["size"])  # данные лежат подряд
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        text = zf.read("flag.txt", pwd=password.encode()).decode()
    return re.search(r"urfu\{[^}]+\}", text).group(0)


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
