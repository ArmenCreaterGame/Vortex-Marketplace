.PHONY: up down logs lint test seed

up:
docker-compose up --build

down:
docker-compose down -v

logs:
docker-compose logs -f

lint:
poetry run ruff check app && poetry run black --check app && poetry run mypy app

test:
poetry run pytest

seed:
poetry run python scripts/seed.py
