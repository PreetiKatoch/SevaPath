.PHONY: install test lint format clean run

install:
	pip install -r requirements.txt

test:
	pytest

test-cov:
	pytest --cov=src --cov-report=html --cov-report=term

test-property:
	pytest -m property

lint:
	flake8 src tests
	mypy src

format:
	black src tests
	isort src tests

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .coverage htmlcov
	rm -f test.db

run:
	python -m src.main

dev:
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

migrate:
	alembic upgrade head

migrate-create:
	alembic revision --autogenerate -m "$(msg)"

migrate-rollback:
	alembic downgrade -1
