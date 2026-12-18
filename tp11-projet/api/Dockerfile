ARG RUNTIME=dependencies
FROM python:3.12-slim AS dependencies
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home app

FROM ${RUNTIME}
WORKDIR /app
COPY api/ ./api/
COPY models/model.pkl ./models/model.pkl
USER app
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
