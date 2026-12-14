#!/usr/bin/env python3
"""Генератор таски «Перехват»: PCAP с HTTP-трафиком внутренней сети.
В дампе: вход сисадмина на портал (логин и пароль открытым текстом в POST)
и скачивание архива secret.zip, закрытого тем же паролем.
Нужны scapy (pip install scapy) и утилита zip.
"""
import random
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from scapy.all import IP, TCP, Ether, Raw, wrpcap

FLAG = "urfu{pcap_never_forgets}"
PASSWORD = "pr0ekt_2026"
CLIENT, SERVER = "10.13.37.23", "10.13.37.5"
CMAC, SMAC = "08:00:27:3a:11:23", "08:00:27:9c:4e:05"

random.seed(1337)
packets = []
clock = [datetime(2026, 12, 4, 9, 40, tzinfo=timezone.utc).timestamp()]


def frame(src, dst, smac, dmac, sport, dport, flags, seq, ack, payload=b""):
    p = Ether(src=smac, dst=dmac) / IP(src=src, dst=dst) / TCP(
        sport=sport, dport=dport, flags=flags, seq=seq, ack=ack, window=64240)
    if payload:
        p = p / Raw(payload)
    clock[0] += random.uniform(0.0005, 0.03)
    p.time = clock[0]
    packets.append(p)


def session(sport, request, response):
    """Одно TCP-соединение: рукопожатие, запрос, ответ (сегментами по 1400 байт), закрытие."""
    c = (CLIENT, SERVER, CMAC, SMAC, sport, 80)
    s = (SERVER, CLIENT, SMAC, CMAC, 80, sport)
    cseq, sseq = random.randrange(10**8, 4 * 10**9), random.randrange(10**8, 4 * 10**9)
    frame(*c, "S", cseq, 0)
    frame(*s, "SA", sseq, cseq + 1)
    frame(*c, "A", cseq + 1, sseq + 1)
    frame(*c, "PA", cseq + 1, sseq + 1, request)
    cseq += 1 + len(request)
    sseq += 1
    frame(*s, "A", sseq, cseq)
    for i in range(0, len(response), 1400):
        seg = response[i:i + 1400]
        frame(*s, "PA" if i + 1400 >= len(response) else "A", sseq, cseq, seg)
        sseq += len(seg)
        frame(*c, "A", cseq, sseq)
    frame(*s, "FA", sseq, cseq)
    frame(*c, "FA", cseq, sseq + 1)
    frame(*s, "A", sseq + 1, cseq + 1)
    clock[0] += random.uniform(0.5, 3)


def req(method, path, extra="", body=b""):
    head = (f"{method} {path} HTTP/1.1\r\nHost: portal.it.local\r\n"
            "User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0\r\n"
            f"{extra}Connection: close\r\n")
    if body:
        head += f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(body)}\r\n"
    return head.encode() + b"\r\n" + body


def resp(status, ctype, body, extra=""):
    head = (f"HTTP/1.1 {status}\r\nServer: nginx/1.24.0\r\nContent-Type: {ctype}\r\n"
            f"Content-Length: {len(body)}\r\n{extra}Connection: close\r\n\r\n")
    return head.encode() + body


with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "flag.txt").write_text(
        f"Резервная копия ключей доступа ИТ-отдела.\nФлаг: {FLAG}\n", encoding="utf-8")
    subprocess.run(["zip", "-q", "-P", PASSWORD, "secret.zip", "flag.txt"], cwd=tmp, check=True)
    archive = Path(tmp, "secret.zip").read_bytes()

portal = "<html><head><meta charset='utf-8'><title>Портал ИТ-отдела</title>" \
         "<link rel='stylesheet' href='/static/style.css'></head><body><h1>Внутренний портал</h1>" \
         "<form method='post' action='/login'><input name='username'><input name='password' " \
         "type='password'><button>Войти</button></form></body></html>"
files_page = "<html><head><meta charset='utf-8'></head><body><h1>Файлы</h1><ul>" \
             "<li><a href='/files/secret.zip'>secret.zip</a> — резервная копия</li></ul></body></html>"
cookie = "Cookie: session=7f3a9c2e41d8b605\r\n"

session(51514, req("GET", "/"), resp("200 OK", "text/html; charset=utf-8", portal.encode()))
session(51516, req("GET", "/static/style.css"),
        resp("200 OK", "text/css", b"body{font-family:sans-serif;margin:40px}input{display:block}"))
session(51518, req("GET", "/favicon.ico"), resp("404 Not Found", "text/html", b"<h1>404</h1>"))
session(51520, req("POST", "/login", body=f"username=sysadmin&password={PASSWORD}".encode()),
        resp("302 Found", "text/html", b"", "Location: /files/\r\nSet-Cookie: session=7f3a9c2e41d8b605\r\n"))
session(51522, req("GET", "/files/", cookie), resp("200 OK", "text/html; charset=utf-8", files_page.encode()))
session(51524, req("GET", "/files/secret.zip", cookie), resp("200 OK", "application/zip", archive))

out = Path(__file__).resolve().parent.parent / "files" / "capture.pcap"
out.parent.mkdir(exist_ok=True)
wrpcap(str(out), packets)
print(f"записано: {out} ({len(packets)} пакетов)")
