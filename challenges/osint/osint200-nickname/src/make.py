#!/usr/bin/env python3
"""Генератор таски «Никнейм»: собирает site/ — «мини-интернет» стенда из трёх вымышленных сайтов:
форум «Канифоль» (есть список участников), соцсеть «ДругоМир» и кодохостинг «КодоСклад»
(списков пользователей нет — профиль открывается только по точному нику).
Цепочка: kedr_fox на форуме -> старый ник foxy_kedrograd в соцсети -> foxy.kedrograd на кодохостинге.
Все персонажи вымышлены. Запуск: python3 src/make.py
"""
from html import escape
from pathlib import Path

FLAG = "urfu{username_pivoting_works}"
SITE = Path(__file__).resolve().parent / "site"
STYLE = ("body{font-family:sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#222}"
         ".post{border-left:3px solid #ccc;padding:4px 12px;margin:12px 0}.sig{color:#666;font-style:italic}"
         "code,pre{background:#f2f2f2;padding:2px 6px}footer{margin-top:40px;color:#888;font-size:14px}")
FOOT = "<footer>Учебный стенд. Все сайты и персонажи вымышлены.</footer>"


def write(path, title, body):
    f = SITE / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><title>{escape(title)}</title>"
                 f"<style>{STYLE}</style></head><body>{body}{FOOT}</body></html>\n", encoding="utf-8")


write("index.html", "Мини-интернет стенда", (
    "<h1>Мини-интернет стенда</h1><ul>"
    "<li><a href='/forum/'>Форум «Канифоль»</a> — радиолюбители и самоделкины</li>"
    "<li><a href='/social/'>«ДругоМир»</a> — социальная сеть</li>"
    "<li><a href='/code/'>«КодоСклад»</a> — хостинг кода</li></ul>"))

# --- форум «Канифоль» ---
members = {
    "kedr_fox": ("2019", 412, "Паяю, собираю метеостанции на ESP32. Кедроград.",
                 "Раньше сидел под ником foxy_kedrograd — под ним меня и в «ДругоМире» найдёте."),
    "radio_ded": ("2011", 3120, "Радиолюбитель с 1979 года.", "Лучший припой — ПОС-61, спорить не буду."),
    "solder_queen": ("2021", 154, "Чиню старую технику.", "Нет ничего, что нельзя починить паяльником."),
    "volt_ivanych": ("2016", 987, "Электрик на пенсии.", "Сначала обесточь — потом трогай."),
    "mcu_master": ("2023", 61, "Микроконтроллеры и умный дом.", "Пишу прошивки за еду."),
}
write("forum/index.html", "Форум «Канифоль»", (
    "<h1>Форум «Канифоль»</h1><p><a href='members.html'>Участники</a></p><h2>Темы</h2>"
    "<ul><li><a href='t/1.html'>Метеостанция на ESP32: делюсь схемой</a> — kedr_fox</li>"
    "<li>Чем отмыть флюс с платы? — solder_queen</li><li>Ремонт лампового приёмника — radio_ded</li></ul>"))
write("forum/members.html", "Участники — Канифоль", "<h1>Участники</h1><ul>" + "".join(
    f"<li><a href='u/{n}/'>{n}</a> — с {y} года, сообщений: {c}</li>" for n, (y, c, _, _) in members.items()) + "</ul>")
for nick, (year, count, about, sig) in members.items():
    write(f"forum/u/{nick}/index.html", f"{nick} — Канифоль", (
        f"<p><a href='../../members.html'>← участники</a></p><h1>{nick}</h1>"
        f"<p>На форуме с {year} года · сообщений: {count}</p><p>О себе: {escape(about)}</p>"
        f"<p class='sig'>Подпись: {escape(sig)}</p>"))
write("forum/t/1.html", "Метеостанция на ESP32", (
    "<h1>Метеостанция на ESP32: делюсь схемой</h1>"
    "<div class='post'><b>kedr_fox:</b> Собрал метеостанцию: ESP32 + BME280, данные шлю на свой сервер. "
    "Схему выложу позже.<p class='sig'>Раньше сидел под ником foxy_kedrograd — под ним меня и в «ДругоМире» найдёте.</p></div>"
    "<div class='post'><b>radio_ded:</b> А питание от чего? Зимой аккумулятор сядет.</div>"
    "<div class='post'><b>kedr_fox:</b> От сети через балкон, аккумулятор только резервный.</div>"))

# --- соцсеть «ДругоМир» ---
write("social/index.html", "ДругоМир", (
    "<h1>«ДругоМир»</h1><p>Социальная сеть для своих. Поиск людей доступен только зарегистрированным.</p>"
    "<p>Профиль открывается по адресу <code>/social/&lt;ник&gt;/</code>.</p>"))
write("social/foxy_kedrograd/index.html", "Лиса из Кедрограда — ДругоМир", (
    "<h1>Лиса из Кедрограда</h1><p>@foxy_kedrograd · Кедроград · электроника, походы, метеостанции</p>"
    "<div class='post'>Собрал третью метеостанцию, стоит на балконе 📡</div>"
    "<div class='post'>Перенёс все свои заметки на «КодоСклад». Ник там тот же, только вместо подчёркивания — точка 😉</div>"
    "<div class='post'>Кто идёт на квест «Знаю Кедроград» в субботу?</div>"))

# --- кодохостинг «КодоСклад» ---
write("code/index.html", "КодоСклад", (
    "<h1>«КодоСклад»</h1><p>Хостинг кода. Списка пользователей нет — "
    "профиль открывается по адресу <code>/code/&lt;ник&gt;/</code>.</p>"))
write("code/foxy.kedrograd/index.html", "foxy.kedrograd — КодоСклад", (
    "<h1>foxy.kedrograd</h1><p>Репозитории:</p><ul>"
    "<li><a href='meteo-esp32/'>meteo-esp32</a> — прошивка метеостанции</li>"
    "<li><a href='notes/'>notes</a> — личные заметки</li></ul>"))
write("code/foxy.kedrograd/meteo-esp32/index.html", "meteo-esp32", (
    "<h1>meteo-esp32</h1><pre>#include &lt;Adafruit_BME280.h&gt;\n// температура, давление, влажность раз в минуту</pre>"))
write("code/foxy.kedrograd/notes/index.html", "notes", (
    "<h1>notes</h1><p>Личные заметки, чтобы не потерять.</p><ul>"
    "<li>Купить датчик BME280 про запас</li><li>Переписать отправку данных на MQTT</li>"
    f"<li>Ответ для тех, кто дошёл до конца: <code>{FLAG}</code></li></ul>"))
print(f"сайт собран: {SITE}")
