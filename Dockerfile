FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./

COPY data/data.csv data/data.csv

RUN uv sync --locked --no-dev --no-install-project

COPY pregnancy-assistant .

RUN uv sync --locked --no-dev

EXPOSE 5000

CMD ["uv", "run", "gunicorn", "--bind", "0.0.0.0:5001", "app:app"]