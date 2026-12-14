#!/usr/bin/env python3
"""web100 «Под капотом» — учебная мишень CTF.

Флаг нигде на экране не виден: он разбит на три части, спрятанные там, куда
обычный посетитель не заглядывает, — в комментарии HTML, в robots.txt и в
JS-файле. Задача участника: открыть исходный код страницы (DevTools / «Просмотр
кода») и собрать части вместе. Уязвимости тут нет — только невнимательность.
"""
from flask import Flask, Response

app = Flask(__name__)

# Флаг: urfu{inspect_the_page_source}
PART1 = "urfu{inspect_"   # прячем в комментарии HTML
PART2 = "the_page_"       # прячем в robots.txt
PART3 = "source}"         # прячем в app.js

PAGE = f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Личный кабинет</title>
  <!-- TODO: убрать отладочную метку перед сдачей: {PART1} -->
  <script src="/static/app.js" defer></script>
</head>
<body>
  <h1>Личный кабинет студента</h1>
  <p>Здесь пока ничего нет. Флага на странице вы не найдёте — ищите под капотом.</p>
</body>
</html>
"""

APP_JS = f"""// Склейка интерфейса. Не забыть вынести константу из кода.
const BUILD_TAG = "{PART3}";
console.log("init", BUILD_TAG);
"""

ROBOTS = f"""User-agent: *
Disallow: /admin
# служебная метка сборки: {PART2}
"""


@app.get("/")
def index():
    return Response(PAGE, mimetype="text/html")


@app.get("/static/app.js")
def app_js():
    return Response(APP_JS, mimetype="application/javascript")


@app.get("/robots.txt")
def robots():
    return Response(ROBOTS, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
