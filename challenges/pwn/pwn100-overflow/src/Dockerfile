# pwn100 «Переполнение» — бинарник раздаётся по TCP через socat
FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends socat && rm -rf /var/lib/apt/lists/*
# тот же бинарник, что получает участник (собран заранее, см. build.sh)
COPY files/task /task
COPY src/flag.txt /flag.txt
RUN chmod +x /task && useradd -m pwn
USER pwn
EXPOSE 8080
# каждое подключение -> свежий процесс задачи
CMD ["socat", "-T60", "TCP-LISTEN:8080,reuseaddr,fork", "EXEC:/task,stderr"]
