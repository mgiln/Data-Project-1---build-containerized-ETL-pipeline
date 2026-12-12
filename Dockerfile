FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY etl/ ./etl/
COPY tests/ ./tests/
COPY data/ ./data/
COPY expected/ ./expected/

CMD ["python", "-m", "etl.pipeline", "--input", "/app/data/nhanes_data_small.csv", "--output", "/app/output"]
