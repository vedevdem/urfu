#!/usr/bin/env python3
"""Первичная настройка CTFd и импорт тасок из challenges/<категория>/<таска>/challenge.yml.

Запуск из корня репозитория, после `docker compose up -d`:
    python3 scripts/setup_ctfd.py              # настройка + импорт всех тасок
    python3 scripts/setup_ctfd.py --only web   # импорт одной категории
    python3 scripts/setup_ctfd.py --dry-run    # только показать, что будет импортировано

Повторный запуск безопасен: уже настроенный CTFd не трогается, существующие
таски обновляются по challenge.yml (флаги, теги, подсказки и файлы пересоздаются).
Параметры берутся из .env: CTFD_URL, CTF_NAME, CTFD_ADMIN_*, CTFD_TEAM_SIZE.
"""
import argparse
import sys
from pathlib import Path

from ctfd_client import REPO_ROOT, CTFdSession, extract_nonce, load_env, require, wait_for_ctfd

try:
    import yaml
except ImportError:
    sys.exit("Нужен модуль PyYAML: sudo apt install python3-yaml")

CATEGORIES = ["web", "crypto", "reverse", "pwn", "forensics", "osint"]


def run_setup(env, url):
    """Мастер первичной настройки CTFd: название, командный режим, админ."""
    sess = CTFdSession(url)
    r = sess.http.get(url + "/setup", timeout=15)
    if "/setup" not in r.url:
        print("• CTFd уже настроен — первичную настройку пропускаю")
        return
    form = {
        "ctf_name": env.get("CTF_NAME", "УрФУ CTF"),
        "ctf_description": "Учебный CTF-стенд дисциплины «Проектный практикум»",
        "user_mode": "teams",  # командный режим: баллы получает команда
        "name": require(env, "CTFD_ADMIN_NAME"),
        "email": require(env, "CTFD_ADMIN_EMAIL"),
        "password": require(env, "CTFD_ADMIN_PASSWORD"),
        "team_size": env.get("CTFD_TEAM_SIZE", "5"),
        "challenge_visibility": "private",  # таски видны только после входа
        "account_visibility": "public",
        "score_visibility": "public",
        "registration_visibility": "public",
        "nonce": extract_nonce(r.text),
    }
    r = sess.http.post(url + "/setup", data=form, timeout=30)
    if "/setup" in r.url:
        sys.exit("Первичная настройка не прошла — проверьте CTFD_ADMIN_* в .env")
    print(f"✔ CTFd настроен: командный режим (teams), админ «{form['name']}»")


THEME_FOOTER = REPO_ROOT / "ctfd" / "theme_footer.html"


def apply_theme(sess):
    """Русификация карточки задания: Admin → Config → Theme → Theme Footer."""
    sess.api("PATCH", "/configs", json={"theme_footer": THEME_FOOTER.read_text(encoding="utf-8")})
    print("✔ Тема: русские подписи в карточке задания (кнопка «Отправить», подсказки, ответы)")


def load_challenges(root, only=None):
    specs = []
    for yml in sorted(Path(root).glob("*/*/challenge.yml")):
        if yml.parent.name.startswith("_") or (only and yml.parent.parent.name != only):
            continue
        spec = yaml.safe_load(yml.read_text(encoding="utf-8"))
        spec["_dir"] = yml.parent
        specs.append(spec)
    return specs


def sync_challenge(sess, spec, existing):
    """Создаёт таску или приводит существующую в соответствие с challenge.yml."""
    name = spec["name"]
    payload = {
        "name": name,
        "category": spec["category"],
        "description": spec.get("description", ""),
        "value": int(spec["value"]),
        "type": spec.get("type", "standard"),
        "state": spec.get("state", "visible"),
        "connection_info": spec.get("connection_info") or None,
        "max_attempts": int(spec.get("attempts", 0)),
    }
    if name in existing:
        cid = existing[name]
        sess.api("PATCH", f"/challenges/{cid}", json=payload)
        for kind in ("flags", "tags", "hints", "files"):
            for item in sess.api("GET", f"/challenges/{cid}/{kind}"):
                sess.api("DELETE", f"/{kind}/{item['id']}")
        action = "обновлена"
    else:
        cid = sess.api("POST", "/challenges", json=payload)["id"]
        action = "создана"

    for flag in spec.get("flags", []):
        if isinstance(flag, str):
            flag = {"type": "static", "content": flag}
        sess.api("POST", "/flags", json={
            "challenge_id": cid, "type": flag.get("type", "static"),
            "content": flag["content"], "data": flag.get("data", ""),
        })
    for tag in spec.get("tags", []):
        sess.api("POST", "/tags", json={"challenge_id": cid, "value": str(tag)})
    for hint in spec.get("hints", []):
        if isinstance(hint, str):
            hint = {"content": hint, "cost": 0}
        sess.api("POST", "/hints", json={
            "challenge_id": cid, "content": hint["content"], "cost": int(hint.get("cost", 0)),
        })
    for rel in spec.get("files", []):
        path = spec["_dir"] / rel
        if not path.is_file():
            raise RuntimeError(f"{name}: нет файла {path}")
        with open(path, "rb") as fh:
            sess.api("POST", "/files", data={"challenge_id": cid, "type": "challenge"},
                     files={"file": (path.name, fh)})
    print(f"✔ {spec['category']} / {name} ({payload['value']}) — {action}")


def main():
    ap = argparse.ArgumentParser(description="Настройка CTFd и импорт тасок")
    ap.add_argument("--only", choices=CATEGORIES, help="импортировать одну категорию")
    ap.add_argument("--dry-run", action="store_true", help="только показать список тасок")
    ap.add_argument("--path", default=REPO_ROOT / "challenges", help="папка с тасками")
    args = ap.parse_args()

    if not Path(args.path).is_dir():
        sys.exit(f"Папка с тасками не найдена: {args.path}")
    env = load_env()
    specs = load_challenges(args.path, args.only)
    if args.dry_run:
        for s in specs:
            print(f"{s['category']:<10} {int(s['value']):>4}  {s['name']}")
        print(f"Всего: {len(specs)}")
        return

    weak = [k for k in ("CTFD_SECRET_KEY", "MARIADB_ROOT_PASSWORD", "MARIADB_PASSWORD") if env.get(k) == "change-me"]
    if weak:
        print(f"⚠ В .env остались значения change-me: {', '.join(weak)} — замените и перезапустите контейнеры")

    url = env.get("CTFD_URL", "http://127.0.0.1:8000").rstrip("/")
    wait_for_ctfd(url)
    run_setup(env, url)
    sess = CTFdSession(url).login(require(env, "CTFD_ADMIN_NAME"), require(env, "CTFD_ADMIN_PASSWORD"))
    apply_theme(sess)
    if not specs:
        print("• Тасок для импорта не найдено")
        return
    existing = {c["name"]: c["id"] for c in sess.api("GET", "/challenges?view=admin")}
    for spec in specs:
        sync_challenge(sess, spec, existing)
    print(f"Готово: тасок импортировано — {len(specs)}")


if __name__ == "__main__":
    main()
