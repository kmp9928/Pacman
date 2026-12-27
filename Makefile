TO_RUN := pacman.py
CONFIG ?= config.json
VENV := .venv
MAZEGEN_ZIP := intra-uuid-46adacc2-8e26-4006-aac6-f9f14664f4c4-7790147-biversen-main.zip
DIST := dist
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
INCLUDE_FILES := \
				bfs.py \
				config_parser.py \
				data_types.py \
				element.py \
				errors.py \
				game.py \
				level.py \
				maze.py \
				models.py \
				pacman.py \
				view_demo.py \
				ui

.PHONY: help install run view lint lint-strict clean debug build

help:
	@echo "Commands:"
	@echo "make install			installs development dependencies: mypy, flake8, pydantic, pyglet and pip(upgrade)"
	@echo "make run				runs pacman.py with a config file (default: config.json)"
	@echo "make view			opens the window with the temporary demo logic"
	@echo "make build			builds the mazegen wheel and installs it in $(VENV)"
	@echo "make debug			runs the main script in pdb"
	@echo "make lint			runs flake8 and mypy tests"
	@echo "make lint-strict		runs flake8 and mypy --strict"
	@echo "make clean			cleans pycache mypy_cache"

install:
ifeq ("$(wildcard $(VENV))","")
	@echo "Virtual environment not found. Creating $(VENV)..."
	@python3 -c "import sys; sys.exit(0) if sys.version_info >= (3,10) \
	else sys.exit(1)" || { echo "Error: Python 3.10+ required"; exit 1; }
	@python3 -m venv $(VENV)
else
	@echo "Virtual environment already exists."
endif
	@$(PYTHON) -m pip install --upgrade pip
	@$(PYTHON) -m pip install -r requirements.txt
	@echo "Dependencies installed"

$(VENV):
	@make install

run: $(VENV)
	@$(PYTHON) $(TO_RUN) $(CONFIG)

view: $(VENV)
	@$(PYTHON) view_demo.py $(CONFIG)


build: $(VENV)
	@$(PIP) wheel --no-deps --wheel-dir $(DIST) $(MAZEGEN_ZIP)
	@$(PIP) install --force-reinstall $(DIST)/mazegen-*.whl
	@echo "mazegen built and installed"


debug: $(VENV)
	@$(PYTHON) -m pdb $(TO_RUN) $(CONFIG)


lint: $(VENV)
	@$(PYTHON) -m flake8 $(INCLUDE_FILES)
	@$(PYTHON) -m mypy \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs $(INCLUDE_FILES)


lint-strict: $(VENV)
	@$(PYTHON) -m flake8 $(INCLUDE_FILES)
	@$(PYTHON) -m mypy --strict $(INCLUDE_FILES)


clean:
	@rm -rf __pycache__ ui/__pycache__ .mypy_cache $(DIST)
	@echo "Cleaned build artifacts and cache files"
