FUNCTION_PATH = data/input/functions_definition.json
INPUT_PATH = data/input/function_calling_tests.json
OUTPUT_PATH = data/output/function_calling_results.json

install:
	uv sync

run:
	uv run python -m src \
		--functions_definition $(FUNCTION_PATH) \
		--input $(INPUT_PATH) \
		--output $(OUTPUT_PATH)

.PHONY: install run