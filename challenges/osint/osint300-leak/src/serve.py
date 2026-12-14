#!/usr/bin/env python3
"""Статический сервер сайта стенда: отдаёт файлы из /site на порту 8080.
Просмотр содержимого папок (листинг) выключен; включается переменной ALLOW_LISTING=1
только там, где открытый листинг — часть таски.
"""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

LISTING = os.environ.get("ALLOW_LISTING") == "1"


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".txt": "text/plain; charset=utf-8",
        ".md": "text/plain; charset=utf-8",
        ".env": "text/plain; charset=utf-8",
    }

    def list_directory(self, path):
        if LISTING:
            return super().list_directory(path)
        self.send_error(404)
        return None


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), partial(Handler, directory="/site"))
    server.serve_forever()
