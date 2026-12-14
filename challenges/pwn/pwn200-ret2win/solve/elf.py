"""Минимальный читатель ELF64 без сторонних библиотек: адрес символа по имени.
Используется решением pwn200, чтобы узнать адрес функции win() в бинарнике.
"""
import struct
from pathlib import Path


def symbol_addr(path, name):
    data = Path(path).read_bytes()
    if data[:4] != b"\x7fELF" or data[4] != 2:
        raise ValueError("не ELF64")
    e = "<" if data[5] == 1 else ">"
    e_shoff = struct.unpack(e + "Q", data[40:48])[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack(e + "HHH", data[58:64])

    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        name_off, s_type = struct.unpack(e + "II", data[off:off + 8])
        s_off, size = struct.unpack(e + "QQ", data[off + 24:off + 40])
        link, info = struct.unpack(e + "II", data[off + 40:off + 48])
        entsize = struct.unpack(e + "Q", data[off + 56:off + 64])[0]
        sections.append(dict(name_off=name_off, type=s_type, off=s_off, size=size,
                             link=link, entsize=entsize))

    shstr = sections[e_shstrndx]

    def secname(s):
        start = shstr["off"] + s["name_off"]
        return data[start:data.index(b"\x00", start)].decode()

    symtab = next(s for s in sections if secname(s) == ".symtab")
    strtab = sections[symtab["link"]]
    for off in range(symtab["off"], symtab["off"] + symtab["size"], symtab["entsize"]):
        st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack(
            e + "IBBHQQ", data[off:off + 24])
        nstart = strtab["off"] + st_name
        sym = data[nstart:data.index(b"\x00", nstart)].decode()
        if sym == name:
            return st_value
    raise KeyError(f"символ {name} не найден")
