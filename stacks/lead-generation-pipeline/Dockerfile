FROM python:3.13-slim
RUN pip install --no-cache-dir scrapy==2.20.0
COPY collect.py leads.py /app/
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python", "/app/leads.py"]
