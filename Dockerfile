FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY src src
COPY data data
RUN pip install --no-cache-dir --no-deps -e . && useradd -m app
USER app
CMD ["uvicorn","documind.api:create_app","--factory","--host","0.0.0.0","--port","8000"]
