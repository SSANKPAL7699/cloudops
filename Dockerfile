FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir uv

COPY . .

RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"

RUN useradd --create-home cloudops \
    && chown -R cloudops:cloudops /app

USER cloudops

EXPOSE 8000

CMD ["sh", "-c", "python -m app.db.init_db && exec python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1"]
