#!/bin/sh
# Сборка бинарника таски (тот же файл идёт и участнику, и в контейнер).
# Запускать из папки таски: sh src/build.sh
set -e
cd "$(dirname "$0")/.."
mkdir -p files
gcc -O0 -fstack-protector-all -no-pie -w -o files/task src/task.c
echo "собрано: files/task"
