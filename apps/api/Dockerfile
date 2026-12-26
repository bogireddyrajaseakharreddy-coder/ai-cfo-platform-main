FROM python:3.14-slim
WORKDIR /code
RUN pip install --no-cache-dir uv
ENV UV_LINK_MODE=copy UV_NO_CACHE=1 PATH="/code/.venv/bin:$PATH"

COPY pyproject.toml uv.lock ./
COPY apps/api/pyproject.toml apps/api/README.md apps/api/
RUN uv sync --frozen --package ai-cfo-api --no-dev --no-install-workspace

COPY apps/api apps/api
WORKDIR /code/apps/api
RUN useradd --no-create-home api
USER api
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
