.PHONY: dev up down build seed migrate revision test test-backend test-frontend logs

dev up:
	docker compose up --build

down:
	docker compose down

build:
	docker compose build

seed:
	docker compose exec backend python -m app.services.demo_data_loader

migrate:
	docker compose exec backend alembic upgrade head

revision:
	docker compose exec backend alembic revision --autogenerate -m "$(m)"

test: test-backend test-frontend

test-backend:
	docker compose exec backend pytest

test-frontend:
	docker compose exec frontend npm test

logs:
	docker compose logs -f
