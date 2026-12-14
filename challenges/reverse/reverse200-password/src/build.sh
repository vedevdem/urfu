#!/bin/sh
# Сборка бинарника таски. Запускать из папки таски: sh src/build.sh
set -e
cd "$(dirname "$0")/.."
mkdir -p files
gcc -O0 -fno-stack-protector -no-pie -o files/task src/task.c
strip --strip-debug files/task   # символы (в т.ч. target) оставляем — задача решается через них
echo "собрано: files/task"
