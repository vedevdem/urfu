#!/usr/bin/env python3
"""web200 «Вход для своих» — учебная мишень CTF (SQL injection).

Форма входа подставляет логин и пароль прямо в текст SQL-запроса через форматную
строку. Это классическая ошибка: ввод пользователя смешивается с кодом запроса,
и подходящая строка в поле логина меняет смысл запроса (auth bypass).
Мишень намеренно уязвима и работает только внутри контейнера стенда — так её
изучают на PortSwigger Web Security Academy и OWASP.

Как чинится в реальном коде: параметризованные запросы (placeholder'ы ?),
то есть данные передаются отдельно от текста запроса. Безопасный вариант
показан ниже в комментарии.
"""
import sqlite3

from flask import Flask, Response, request

app = Flask(__name__)
FLAG = "urfu{sql_injection_bypass_login}"


def db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (username TEXT, password TEXT)")
    conn.execute("INSERT INTO users VALUES ('admin', 'S3cr3t_" + "unguessable_pw!')")
    conn.execute("INSERT INTO users VALUES ('student', 'qwerty')")
    return conn


FORM = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<title>Вход для своих</title></head><body>
<h1>Вход для своих</h1>
<p>{msg}</p>
<form method="post">
  <p>Логин: <input name="username"></p>
  <p>Пароль: <input name="password" type="password"></p>
  <button type="submit">Войти</button>
</form>
<p style="color:#888">Подсказка: обычному студенту сюда нельзя. Войдите как admin.</p>
</body></html>"""


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return Response(FORM.format(msg="Введите логин и пароль."), mimetype="text/html")

    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # УЯЗВИМО: ввод подставлен прямо в текст запроса.
    query = (
        "SELECT username FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    # Безопасно было бы так:
    #   cur.execute("SELECT username FROM users WHERE username=? AND password=?",
    #               (username, password))

    conn = db()
    try:
        row = conn.execute(query).fetchone()
    except sqlite3.Error as exc:
        return Response(FORM.format(msg=f"Ошибка запроса: {exc}"), mimetype="text/html")
    finally:
        conn.close()

    if row and row[0] == "admin":
        return Response(f"<h1>Добро пожаловать, admin!</h1><p>Флаг: {FLAG}</p>",
                        mimetype="text/html")
    if row:
        return Response(FORM.format(msg=f"Вы вошли как {row[0]}, но флаг виден только admin."),
                        mimetype="text/html")
    return Response(FORM.format(msg="Неверный логин или пароль."), mimetype="text/html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
