PYTHON = uv run python

FUNCTION_PATH = data/input/functions_definition.json
INPUT_PATH = data/input/function_calling_tests.json
OUTPUT_PATH = data/output/function_calls.json

install:
	uv sync

run:
	$(PYTHON) -m src \
		--functions_definition $(FUNCTION_PATH) \
		--input $(INPUT_PATH) \
		--output $(OUTPUT_PATH)

debug:
	$(PYTHON) -m pdb -m src \
		--functions_definition $(FUNCTION_PATH) \
		--input $(INPUT_PATH) \
		--output $(OUTPUT_PATH)
clean:
	rm -rf .mypy_cache .pytest_cache __pycache__

fclean: clean
	rm -rf .venv

lint:
	$(PYTHON) -m flake8 . --exclude=.venv,llm_sdk
	$(PYTHON) -m mypy . \
		--exclude '(^|/)(\.venv|llm_sdk)/' \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 . --exclude=.venv,llm_sdk
	$(PYTHON) -m mypy . \
		--exclude '(^|/)(\.venv|llm_sdk)/' \
		--strict

.PHONY: install run debug clean fclean lint lint-strict