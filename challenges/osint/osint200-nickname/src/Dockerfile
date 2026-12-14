# osint200 «Никнейм» — мини-интернет: форум, соцсеть, кодохостинг (всё вымышлено)
FROM python:3.12-slim
COPY serve.py /serve.py
COPY site /site
RUN useradd -m runner
USER runner
EXPOSE 8080
CMD ["python", "/serve.py"]
