#!/usr/bin/env python3
"""Решение forensics200: разбираем PCAP без сторонних библиотек.
1) собираем TCP-потоки (склеиваем сегменты по номерам seq);
2) в POST /login находим пароль, переданный открытым текстом;
3) из HTTP-ответа с Content-Type: application/zip достаём архив;
4) открываем архив этим паролем и читаем флаг.
Запуск: python3 solve/solve.py [путь к capture.pcap]
"""
import io
import re
import struct
import sys
import zipfile
from pathlib import Path
from urllib.parse import parse_qs

EXPECTED = "urfu{pcap_never_forgets}"
DEFAULT = Path(__file__).resolve().parent.parent / "files" / "capture.pcap"


def read_pcap(path):
    """Отдаёт сырые кадры из файла формата pcap (libpcap)."""
    data = Path(path).read_bytes()
    endian = "<" if data[:4] in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
    pos = 24  # глобальный заголовок pcap
    while pos + 16 <= len(data):
        _, _, incl_len, _ = struct.unpack(endian + "IIII", data[pos:pos + 16])
        yield data[pos + 16:pos + 16 + incl_len]
        pos += 16 + incl_len


def tcp_streams(path):
    """{(ip_src, порт_src, ip_dst, порт_dst): склеенная полезная нагрузка}"""
    streams = {}
    for fr in read_pcap(path):
        if fr[12:14] != b"\x08\x00":  # Ethernet: не IPv4
            continue
        ip = fr[14:]
        if ip[9] != 6:  # не TCP
            continue
        ihl = (ip[0] & 0x0F) * 4
        total = struct.unpack(">H", ip[2:4])[0]
        src, dst = ".".join(map(str, ip[12:16])), ".".join(map(str, ip[16:20]))
        tcp = ip[ihl:total]
        sport, dport, seq = struct.unpack(">HHI", tcp[:8])
        payload = tcp[(tcp[12] >> 4) * 4:]
        if payload:
            streams.setdefault((src, sport, dst, dport), {})[seq] = payload
    return {key: b"".join(segs[s] for s in sorted(segs)) for key, segs in streams.items()}


def solve(path):
    password = archive = None
    for (src, sport, dst, dport), data in tcp_streams(path).items():
        head, _, body = data.partition(b"\r\n\r\n")
        if dport == 80 and head.startswith(b"POST /login"):
            form = parse_qs(body.decode())
            password = form["password"][0]
            print(f"POST /login от {src}: {form['username'][0]} / {password}", file=sys.stderr)
        if sport == 80 and b"Content-Type: application/zip" in head:
            archive = body
            print(f"архив из ответа сервера {src}: {len(body)} байт", file=sys.stderr)
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        text = zf.read("flag.txt", pwd=password.encode()).decode()
    return re.search(r"urfu\{[^}]+\}", text).group(0)


if __name__ == "__main__":
    flag = solve(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
