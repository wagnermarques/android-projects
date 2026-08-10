# android-device-admin — development tasks
#
# All targets run inside the local virtualenv (./venv). Run `make install`
# once to create it and install both runtime and development dependencies.

VENV    := venv
PY      := $(VENV)/bin/python
PIP     := $(VENV)/bin/pip
PYTEST  := $(VENV)/bin/pytest
RUFF    := $(VENV)/bin/ruff

SRC     := src main.py
TESTS   := tests

.DEFAULT_GOAL := help
.PHONY: help venv install test test-verbose coverage lint format format-check check run clean

help: ## Show this help
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

$(PY):
	python3 -m venv $(VENV)

venv: $(PY) ## Create the virtualenv if it does not exist

install: venv ## Install runtime + development dependencies
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements-dev.txt

test: ## Run the unit test suite
	$(PYTEST)

test-verbose: ## Run the test suite with verbose output
	$(PYTEST) -vv

coverage: ## Run tests and report coverage for src/
	$(PYTEST) --cov=src --cov-report=term-missing

lint: ## Check code style and common errors (no changes written)
	$(RUFF) check $(SRC) $(TESTS)
	$(RUFF) format --check $(SRC) $(TESTS)

format: ## Auto-format the code and apply safe lint fixes
	$(RUFF) check --fix $(SRC) $(TESTS)
	$(RUFF) format $(SRC) $(TESTS)

format-check: ## Verify formatting without writing changes
	$(RUFF) format --check $(SRC) $(TESTS)

check: lint test ## Run lint and tests (what CI should run)

run: ## Launch the interactive CLI
	$(PY) main.py

clean: ## Remove caches and build artifacts
	find . -path ./$(VENV) -prune -o -type d -name __pycache__ -print0 | xargs -0 rm -rf
	rm -rf .pytest_cache .ruff_cache .coverage htmlcov
