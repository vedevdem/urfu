"""Мини-клиент CTFd: чтение .env, ожидание запуска, вход и запросы к API.

Работает как браузер: держит cookie-сессию и CSRF-nonce (одноразовый токен
защиты от подделки запросов), поэтому API-токены создавать не нужно.
Используется в setup_ctfd.py и smoke_test.py.
"""
import os
import re
import sys
import time
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("Нужен модуль requests: sudo apt install python3-requests")

REPO_ROOT = Path(__file__).resolve().parent.parent
NONCE_RE = re.compile(r"""csrfNonce['"]?\s*:\s*["']([^"']+)["']""")
FORM_NONCE_RE = re.compile(r'name="nonce"[^>]*value="([^"]+)"')


def load_env(path=None):
    """Читает .env (KEY=VALUE); переменные окружения CTFD_*/CTF_* его перекрывают."""
    env = {}
    path = Path(path) if path else REPO_ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    for key, value in os.environ.items():
        if key.startswith(("CTFD_", "CTF_")):
            env[key] = value
    return env


def require(env, key):
    value = env.get(key, "")
    if not value or value == "change-me":
        sys.exit(f"Заполните {key} в .env (сейчас пусто или change-me)")
    return value


def extract_nonce(html):
    match = NONCE_RE.search(html) or FORM_NONCE_RE.search(html)
    if not match:
        raise RuntimeError("Не нашёл CSRF-nonce на странице CTFd")
    return match.group(1)


def wait_for_ctfd(url, timeout=180):
    """Ждёт, пока CTFd начнёт отвечать (после docker compose up это до минуты)."""
    deadline = time.time() + timeout
    last = "нет ответа"
    while time.time() < deadline:
        try:
            r = requests.get(f"{url}/healthcheck", timeout=5, allow_redirects=False)
            if r.status_code in (200, 302):
                return
            last = f"HTTP {r.status_code}"
        except requests.RequestException as exc:
            last = exc.__class__.__name__
        time.sleep(3)
    sys.exit(f"CTFd не ответил за {timeout} с ({last}). Проверьте: docker compose ps и docker compose logs ctfd")


class CTFdSession:
    """Сессия как у человека в браузере: cookie + CSRF-nonce."""

    def __init__(self, url):
        self.url = url.rstrip("/")
        self.http = requests.Session()
        self.nonce = None

    def get_page(self, path):
        r = self.http.get(self.url + path, timeout=15)
        r.raise_for_status()
        self.nonce = extract_nonce(r.text)
        return r

    def login(self, name, password):
        self.get_page("/login")
        r = self.http.post(
            self.url + "/login",
            data={"name": name, "password": password, "nonce": self.nonce},
            timeout=15,
        )
        if "/login" in r.url:
            raise RuntimeError(f"Не удалось войти как {name}: проверьте логин и пароль")
        self.nonce = extract_nonce(r.text)  # после входа CTFd выдаёт новый nonce
        return self

    def api(self, method, path, *, json=None, data=None, files=None, check=True):
        """Запрос к /api/v1. Возвращает поле data из ответа."""
        headers = {"CSRF-Token": self.nonce}
        if files is not None:
            data = dict(data or {}, nonce=self.nonce)
        elif json is None and method != "GET":
            json = {}
        r = self.http.request(
            method, f"{self.url}/api/v1{path}",
            headers=headers, json=json, data=data, files=files, timeout=60,
        )
        try:
            body = r.json()
        except ValueError:
            body = {}
        if check and (r.status_code >= 400 or body.get("success") is False):
            detail = body.get("errors") or body.get("message") or r.text[:300]
            raise RuntimeError(f"{method} /api/v1{path} -> HTTP {r.status_code}: {detail}")
        return body.get("data", body)
