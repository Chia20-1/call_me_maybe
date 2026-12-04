export PATH := $(PATH):$(HOME)/.local/bin

uv:
	@if command -v uv >/dev/null 2>&1; then \
		echo "Status: uv is already available."; \
	else \
		echo "Status: uv not found; installing it..."; \
		curl -LsSf https://astral.sh/uv/install.sh | \
			UV_UNMANAGED_INSTALL="$(HOME)/.local/bin" sh || exit 1; \
		command -v uv >/dev/null 2>&1 || { echo "uv installation failed" >&2; exit 1; }; \
	fi

install: uv
	uv sync

run: install
	uv run python -m src

.PHONY: install uv