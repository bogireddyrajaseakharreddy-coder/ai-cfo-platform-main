.PHONY: api web migrate test lint

api:
	cd apps/api && uv run uvicorn app.main:app --reload

web:
	npm run dev

migrate:
	cd apps/api && uv run alembic upgrade head

test:
	cd apps/api && uv run pytest

lint:
	cd apps/api && uv run ruff check .
