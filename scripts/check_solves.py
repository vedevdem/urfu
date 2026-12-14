#!/usr/bin/env python3
"""Прогоняет solve/solve.py каждой таски и сверяет вывод с флагом из challenge.yml.

Таски-файлы (crypto и т. п.) решаются по своим файлам; таски-сервисы (web)
решаются по запущенным контейнерам на localhost — поднимите стенд перед запуском:
    docker compose up -d --build
    python3 scripts/check_solves.py [--only web]

Код возврата 0, только если все проверенные solve-скрипты вернули верный флаг.
"""
import argparse
import subprocess
import sys
from pathlib import Path

from ctfd_client import REPO_ROOT

try:
    import yaml
except ImportError:
    sys.exit("Нужен модуль PyYAML: sudo apt install python3-yaml")


def main():
    ap = argparse.ArgumentParser(description="Проверка решаемости тасок")
    ap.add_argument("--only", help="только одна категория (web, crypto, ...)")
    args = ap.parse_args()

    ok = fail = skip = 0
    for yml in sorted((REPO_ROOT / "challenges").glob("*/*/challenge.yml")):
        task = yml.parent
        if task.name.startswith("_") or (args.only and task.parent.name != args.only):
            continue
        spec = yaml.safe_load(yml.read_text(encoding="utf-8"))
        flags = [f if isinstance(f, str) else f["content"] for f in spec.get("flags", [])]
        solve = task / "solve" / "solve.py"
        label = f"{task.parent.name}/{task.name}"
        if not solve.is_file():
            print(f"… {label}: нет solve.py — пропуск")
            skip += 1
            continue
        try:
            out = subprocess.run([sys.executable, str(solve)], capture_output=True,
                                 text=True, timeout=120, cwd=task)
        except subprocess.TimeoutExpired:
            print(f"✘ {label}: solve.py завис (120 с)")
            fail += 1
            continue
        got = (out.stdout.strip().splitlines() or [""])[-1].strip()
        if got in flags:
            print(f"✔ {label}: {got}")
            ok += 1
        else:
            print(f"✘ {label}: получено {got!r}, ожидалось {flags}")
            if out.stderr.strip():
                print("   stderr:", out.stderr.strip().splitlines()[-1])
            fail += 1

    print(f"\nИтог: ✔ {ok}  ✘ {fail}  … {skip}")
    sys.exit(0 if fail == 0 and ok > 0 else 1)


if __name__ == "__main__":
    main()
