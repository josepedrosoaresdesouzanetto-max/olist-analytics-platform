PYTHON ?= python
.PHONY: setup download pipeline test lint all
setup:
	$(PYTHON) -m pip install -e ".[dev]"
download:
	$(PYTHON) -m olist.cli download
pipeline:
	$(PYTHON) -m olist.cli pipeline
test:
	$(PYTHON) -m pytest
lint:
	$(PYTHON) -m ruff check src tests scripts
all: download pipeline lint test
