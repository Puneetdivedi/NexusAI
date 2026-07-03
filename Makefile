.PHONY: install lint type test check arch

install:
	python -m pip install -e ".[dev]"
	pre-commit install

lint:
	ruff check src tests
	ruff format --check src tests

type:
	mypy

test:
	pytest -q

arch:
	lint-imports

check: lint type arch test
