FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api/ ./api/
COPY models/model.pkl ./models/model.pkl

ARG API_VERSION=1.0
ARG MODEL_FILENAME=model.pkl
ENV API_VERSION=${API_VERSION} MODEL_FILENAME=${MODEL_FILENAME}

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
