PYTHON = $(VENV)/bin/python3
VENV ?= .venv
MAIN ?= src/main.py
ARGS ?=

# List of maps by level
## Easy
MAP ?= maps/easy/01_linear_path.txt
# MAP ?= maps/easy/02_simple_fork.txt
# MAP ?= maps/easy/03_basic_capacity.txt
## Medium
# MAP ?= maps/medium/01_dead_end_trap.txt
# MAP ?= maps/medium/02_circular_loop.txt
# MAP ?= maps/medium/03_priority_puzzle.txt
## Hard
# MAP ?= maps/hard/01_maze_nightmare.txt
# MAP ?= maps/hard/02_capacity_hell.txt
# MAP ?= maps/hard/03_ultimate_challenge.txt
## Challenger
# MAP ?= maps/challenger/01_the_impossible_dream.txt

export PATH := $(VENV)/bin:$(PATH)

.PHONY: install run debug clean lint lint-strict check-venv

# Checks venv
check-venv:
	@test -d $(VENV) || (echo "Error: Virtual environment '$(VENV)' does not exist. Run 'make install' first." && exit 1)

install:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt

# Adds 'check-venv' before run command
run: check-venv
	PYGAME_HIDE_SUPPORT_PROMPT=1 $(PYTHON) $(MAIN) $(MAP) $(ARGS)

run-cli: check-venv
	PYGAME_HIDE_SUPPORT_PROMPT=1 $(PYTHON) $(MAIN) $(MAP) --display terminal $(ARGS)

run-gui: check-venv
	PYGAME_HIDE_SUPPORT_PROMPT=1 $(PYTHON) $(MAIN) $(MAP) --display gui $(ARGS)

debug: check-venv
	$(PYTHON) -m pdb $(MAIN) $(MAP)

lint: check-venv
	flake8 . --exclude=.venv,venv,env,__pycache__,.git
	mypy . --explicit-package-bases --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs --exclude=.venv,venv,env,__pycache__,.git

lint-strict: check-venv
	flake8 . --exclude=.venv,venv,env,__pycache__,.git
	mypy . --strict

clean:
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.py[co]" -delete
	rm -rf .mypy_cache .pytest_cache .ruff_cache build dist *.egg-info