# web300 «Шаблонизатор» — учебная мишень (SSTI)
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask==3.1.0 gunicorn==23.0.0
COPY app.py /app/app.py
# Флаг лежит отдельным файлом — его и читают эксплуатацией SSTI
RUN echo 'urfu{ssti_leads_to_rce}' > /flag.txt && useradd -m runner && chown runner /flag.txt
USER runner
EXPOSE 8080
CMD ["gunicorn", "-b", "0.0.0.0:8080", "-w", "2", "app:app"]
