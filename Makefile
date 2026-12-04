.PHONY: lint test

lint:
	python -m ruff check src tests

test:
	python -m pytest -v
