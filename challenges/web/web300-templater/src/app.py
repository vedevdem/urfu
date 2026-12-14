#!/usr/bin/env python3
"""web300 «Шаблонизатор» — учебная мишень CTF (SSTI, Server-Side Template Injection).

Генератор поздравительных открыток подставляет имя прямо в шаблон Jinja2 через
render_template_string. Значит, ввод пользователя исполняется как код шаблона:
{{ 7*7 }} вернёт 49. Через выражения шаблона можно добраться до объектов Python
и прочитать файл с флагом.

Чтобы было не совсем просто (уровень 300), стоит простой чёрный список: имена
самых очевидных способов выполнить команду заблокированы. Его обходят, читая файл
штатной функцией open() вместо запуска shell.

Мишень намеренно уязвима и работает только внутри контейнера стенда.
Как чинится: не подставлять ввод в шаблон; рендерить данные через параметры
({{ name }} с передачей name=...), а не склейкой строк. Чёрные списки — ненадёжная
защита, их и демонстрирует эта задача.
"""
import os

from flask import Flask, render_template_string, request

app = Flask(__name__)
FLAG_PATH = os.environ.get("FLAG_PATH", "/flag.txt")

# Чёрный список: самые прямые способы выполнить команду ОС. Блокировка
# по подстроке, без учёта регистра. Чтение файла функцией open() он не ловит —
# в этом и соль задачи: фильтр неполон.
BLOCKLIST = ["popen", "system", "subprocess", "import", "eval", "exec", "spawn", "os."]

FORM = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<title>Открытка</title></head><body>
<h1>Генератор открыток</h1>
<form method="get">
  <p>Ваше имя: <input name="name" value="{name}"></p>
  <button type="submit">Сделать открытку</button>
</form>
<hr>{card}
</body></html>"""


@app.get("/")
def index():
    name = request.args.get("name", "")
    card = ""
    if name:
        lowered = name.lower()
        if any(bad in lowered for bad in BLOCKLIST):
            card = "<p>Такое имя использовать нельзя.</p>"
        else:
            # УЯЗВИМО: ввод склеивается с текстом шаблона и исполняется.
            # Безопасно: render_template_string("Привет, {{ name }}!", name=name)
            tpl = "<p>Открытка готова! Привет, " + name + "!</p>"
            try:
                card = render_template_string(tpl)
            except Exception as exc:  # noqa: BLE001 — показываем ошибку, это учебный стенд
                card = f"<p>Ошибка шаблона: {exc}</p>"
    return FORM.format(name="", card=card)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
