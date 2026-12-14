# web200 «Вход для своих» — учебная мишень (SQL injection)
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask==3.1.0 gunicorn==23.0.0
COPY app.py /app/app.py
RUN useradd -m runner
USER runner
EXPOSE 8080
CMD ["gunicorn", "-b", "0.0.0.0:8080", "-w", "2", "app:app"]
