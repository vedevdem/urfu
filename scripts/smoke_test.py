#!/usr/bin/env python3
"""Проверка командного зачёта: баллы за решённую таску получает команда, а не один участник.

Что делает:
  1. создаёт временную таску и две команды (alpha, beta) по два участника;
  2. участник alpha1 сдаёт флаг;
  3. проверяет: alpha2 видит таску решённой, повторная сдача баллов не даёт,
     в скорборде у alpha 100 баллов, у beta — 0;
  4. удаляет всё временное (если не указан --keep).

Запуск из корня репозитория, после setup_ctfd.py:
    python3 scripts/smoke_test.py
"""
import argparse
import secrets
import sys

from ctfd_client import CTFdSession, load_env, require, wait_for_ctfd


def main():
    ap = argparse.ArgumentParser(description="Проверка командного зачёта CTFd")
    ap.add_argument("--keep", action="store_true", help="не удалять тестовые данные")
    args = ap.parse_args()

    env = load_env()
    url = env.get("CTFD_URL", "http://127.0.0.1:8000").rstrip("/")
    wait_for_ctfd(url)
    admin = CTFdSession(url).login(require(env, "CTFD_ADMIN_NAME"), require(env, "CTFD_ADMIN_PASSWORD"))

    tag = secrets.token_hex(3)
    flag = f"urfu{{smoke_{secrets.token_hex(8)}}}"
    created = {"challenge": None, "users": [], "teams": []}
    results = []

    def check(cond, text):
        results.append(bool(cond))
        print(("✔ " if cond else "✘ ") + text)

    try:
        chal = admin.api("POST", "/challenges", json={
            "name": f"SMOKE-{tag}", "category": "smoke", "value": 100,
            "description": "Временная таска проверки, удаляется автоматически",
            "type": "standard", "state": "visible",
        })
        created["challenge"] = chal["id"]
        admin.api("POST", "/flags", json={"challenge_id": chal["id"], "type": "static", "content": flag})

        creds, team_names = {}, {}
        for t in ("alpha", "beta"):
            team = admin.api("POST", "/teams", json={"name": f"smoke-{t}-{tag}", "password": secrets.token_hex(8)})
            created["teams"].append(team["id"])
            team_names[t] = team["name"]
            for n in (1, 2):
                pwd = secrets.token_hex(8)
                user = admin.api("POST", "/users", json={
                    "name": f"smoke-{t}{n}-{tag}", "email": f"smoke-{t}{n}-{tag}@ctf.local", "password": pwd,
                })
                created["users"].append(user["id"])
                admin.api("POST", f"/teams/{team['id']}/members", json={"user_id": user["id"]})
                creds[f"{t}{n}"] = (user["name"], pwd)
        print(f"• созданы таска SMOKE-{tag} и команды {team_names['alpha']}, {team_names['beta']} (по 2 участника)")

        alpha1 = CTFdSession(url).login(*creds["alpha1"])
        res = alpha1.api("POST", "/challenges/attempt", json={"challenge_id": chal["id"], "submission": flag})
        check(res.get("status") == "correct", "alpha1 сдал флаг — ответ «correct»")

        alpha2 = CTFdSession(url).login(*creds["alpha2"])
        info = alpha2.api("GET", f"/challenges/{chal['id']}")
        check(info.get("solved_by_me") is True, "alpha2 флаг не сдавал, но видит таску решённой — решение засчитано команде")
        res = alpha2.api("POST", "/challenges/attempt", json={"challenge_id": chal["id"], "submission": flag})
        check(res.get("status") == "already_solved", "повторная сдача от alpha2 баллов второй раз не даёт")

        board = {row["name"]: row for row in admin.api("GET", "/scoreboard")}
        alpha_row = board.get(team_names["alpha"], {})
        check(alpha_row.get("score") == 100, "в скорборде у команды alpha 100 баллов")
        check(team_names["beta"] not in board or board[team_names["beta"]].get("score") == 0,
              "у команды beta 0 баллов")
        members = {m["name"]: m.get("score") for m in alpha_row.get("members", [])}
        print(f"• вклад участников alpha: {members} — баллы суммируются в команду")
    except Exception as exc:  # noqa: BLE001 — показываем любую ошибку и всё равно убираем за собой
        check(False, f"ошибка: {exc}")
    finally:
        if not args.keep:
            if created["challenge"]:
                admin.api("DELETE", f"/challenges/{created['challenge']}", check=False)
            for uid in created["users"]:
                admin.api("DELETE", f"/users/{uid}", check=False)
            for tid in created["teams"]:
                admin.api("DELETE", f"/teams/{tid}", check=False)
            print("• временные таска, команды и участники удалены")

    passed = all(results) and results
    print("ИТОГ: командный зачёт работает" if passed else "ИТОГ: есть ошибки — см. строки с ✘")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
