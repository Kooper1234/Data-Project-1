FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
COPY tests/ ./tests/
# Lets tests/check_pipeline.py import from src/pipeline.py
ENV PYTHONPATH=/app/src

ENTRYPOINT ["python", "src/pipeline.py"]