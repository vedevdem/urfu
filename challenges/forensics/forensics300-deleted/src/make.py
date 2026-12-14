#!/usr/bin/env python3
"""Генератор таски «Удалённое»: побайтовый образ флешки (FAT12, 2 МБ).
На флешке: .bash_history с командой, которой создавали архив (в ней пароль),
папка docs/ с документами и удалённый docs/secret.zip — запись в каталоге
помечена как удалённая, а данные архива остались на диске.
Нужны утилиты mtools (mformat, mmd, mcopy, mdel) и zip.
"""
import os
import subprocess
import tempfile
from pathlib import Path

FLAG = "urfu{deleted_is_not_gone}"
PASSWORD = "Kedr#Sever77"
OUT = Path(__file__).resolve().parent.parent / "files" / "usb.img"
ENV = dict(os.environ, MTOOLS_SKIP_CHECK="1")


def mtool(*args):
    subprocess.run(list(args), check=True, env=ENV)


with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    (t / "flag.txt").write_text(f"Ключ от сервера сборки.\nФлаг: {FLAG}\n", encoding="utf-8")
    subprocess.run(["zip", "-q", "-P", PASSWORD, "secret.zip", "flag.txt"], cwd=tmp, check=True)
    (t / "bash_history").write_text("\n".join([
        "ls -la /media/usb",
        "cd ~/work",
        "nano report.txt",
        f"zip -P '{PASSWORD}' secret.zip flag.txt",
        "rm flag.txt",
        "cp secret.zip report.txt /media/usb/docs/",
        "rm /media/usb/docs/secret.zip",
        "ls /media/usb/docs",
        "exit",
    ]) + "\n", encoding="utf-8")
    (t / "notes.txt").write_text(
        "Дела на неделю:\n- сдать отчёт по командировке\n- вернуть флешку в ИТ-отдел\n"
        "- ничего лишнего на ней не оставлять!\n", encoding="utf-8")
    (t / "report.txt").write_text(
        "Отчёт о командировке в Кедроград (вымышленный документ для учебного стенда).\n"
        "Встречи прошли по плану, замечаний нет.\n", encoding="utf-8")

    img = t / "usb.img"
    img.write_bytes(b"\x00" * 2 * 1024 * 1024)
    mtool("mformat", "-i", str(img), "-T", "4096", "-h", "2", "-s", "32", "-v", "USB_DISK", "::")
    mtool("mmd", "-i", str(img), "::/docs")
    mtool("mcopy", "-i", str(img), str(t / "bash_history"), "::/.bash_history")
    mtool("mcopy", "-i", str(img), str(t / "notes.txt"), "::/docs/notes.txt")
    mtool("mcopy", "-i", str(img), str(t / "secret.zip"), "::/docs/secret.zip")
    mtool("mcopy", "-i", str(img), str(t / "report.txt"), "::/docs/report.txt")
    mtool("mdel", "-i", str(img), "::/docs/secret.zip")  # «удаляем»: стирается запись, не данные

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(img.read_bytes())
print(f"записано: {OUT}")
