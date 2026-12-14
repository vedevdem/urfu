#!/usr/bin/env python3
"""Генератор таски «Утечка»: сайт вымышленной компании «Кедроградские метеосистемы»
и история git-репозитория, из которого сайт выкатывают.
1) пишет site/ — текущую версию сайта (в config/deploy.env токена уже нет);
2) собирает во временной папке репозиторий из трёх коммитов: сайт -> конфиг с токеном -> токен убран;
3) упаковывает его папку .git в git-leak.tar.gz — Dockerfile распакует её в /site/.git.
Папку .git нельзя хранить в нашем репозитории напрямую, поэтому — архив. Нужен git.
"""
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

FLAG = "urfu{git_history_leaks_secrets}"
SRC = Path(__file__).resolve().parent
SITE = SRC / "site"
STYLE = ("body{font-family:sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#222}"
         "nav a{margin-right:16px}footer{margin-top:40px;color:#888;font-size:14px}")
NAV = "<nav><a href='index.html'>О компании</a><a href='team.html'>Команда</a><a href='contacts.html'>Контакты</a></nav>"
FOOT = "<footer>Учебный сайт вымышленной компании. Все имена и адреса выдуманы.</footer>"


def page(title, body):
    return (f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><title>{title}</title>"
            f"<style>{STYLE}</style></head><body>{NAV}{body}{FOOT}</body></html>\n")


FILES = {
    "index.html": page("Кедроградские метеосистемы", (
        "<h1>Кедроградские метеосистемы</h1><p>Делаем метеостанции для школ, фермеров и туристических баз. "
        "Наши станции работают в 40 сёлах Кедроградского района.</p>")),
    "team.html": page("Команда", (
        "<h1>Команда</h1><ul><li><b>Анна Кедрова</b> — директор</li>"
        "<li><b>Илья Северов</b> — DevOps. Выкатывает сайт прямо из git-репозитория: "
        "<code>git pull</code> на сервере — и готово 🙂</li>"
        "<li><b>Мария Ветрова</b> — дизайнер</li></ul>")),
    "contacts.html": page("Контакты", (
        "<h1>Контакты</h1><p>г. Кедроград, ул. Метеорологов, 7</p><p>info@kmeteo.example</p>")),
    "robots.txt": "User-agent: *\nDisallow: /.git/\nDisallow: /config/\n",
}
DEPLOY_WITH_TOKEN = f"# Настройки деплоя сайта\nDEPLOY_HOST=web01.kmeteo.example\nDEPLOY_TOKEN={FLAG}\n"
DEPLOY_CLEAN = "# Настройки деплоя сайта\nDEPLOY_HOST=web01.kmeteo.example\nDEPLOY_TOKEN=${DEPLOY_TOKEN}\n"


def write_tree(root, deploy=None):
    for name, text in FILES.items():
        (root / name).write_text(text, encoding="utf-8")
    if deploy is not None:
        (root / "config").mkdir(exist_ok=True)
        (root / "config" / "deploy.env").write_text(deploy, encoding="utf-8")


# 1) текущая версия сайта
if SITE.exists():
    shutil.rmtree(SITE)
SITE.mkdir()
write_tree(SITE, DEPLOY_CLEAN)

# 2) история репозитория
with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp)

    def git(*args, date=None):
        env = dict(os.environ, GIT_AUTHOR_NAME="Илья Северов", GIT_AUTHOR_EMAIL="i.severov@kmeteo.example",
                   GIT_COMMITTER_NAME="Илья Северов", GIT_COMMITTER_EMAIL="i.severov@kmeteo.example")
        if date:
            env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)

    git("init", "-q", "-b", "master")
    git("config", "remote.origin.url", "git@git.kmeteo.example:web/site.git")
    write_tree(repo)
    git("add", "-A")
    git("commit", "-q", "-m", "Первая версия сайта", date="2026-10-02T11:04:00+05:00")
    write_tree(repo, DEPLOY_WITH_TOKEN)
    git("add", "-A")
    git("commit", "-q", "-m", "Настройки деплоя", date="2026-10-09T18:47:00+05:00")
    write_tree(repo, DEPLOY_CLEAN)
    git("add", "-A")
    git("commit", "-q", "-m", "Убрал токен из репозитория", date="2026-10-10T09:12:00+05:00")

    # 3) упаковываем .git для Dockerfile
    with tarfile.open(SRC / "git-leak.tar.gz", "w:gz") as tar:
        tar.add(repo / ".git", arcname=".git")
print(f"сайт: {SITE}; история: {SRC / 'git-leak.tar.gz'}")
