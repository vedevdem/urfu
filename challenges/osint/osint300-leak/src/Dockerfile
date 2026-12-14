# osint300 «Утечка» — сайт вымышленной компании с открытой папкой .git
FROM python:3.12-slim
COPY serve.py /serve.py
COPY site /site
# история репозитория: ADD сам распакует архив -> /site/.git
ADD git-leak.tar.gz /site/
# листинг папок включён намеренно — это и есть уязвимость таски
ENV ALLOW_LISTING=1
RUN useradd -m runner
USER runner
EXPOSE 8080
CMD ["python", "/serve.py"]
