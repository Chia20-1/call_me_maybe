*This project has been created as part of the 42 curriculum by chilim*

# Call Me Maybe

## Description

## Instructions

### Prerequisites

1. Check that `uv` is available. It manages the project's Python environment and dependencies.

   ```sh
   uv --version
   ```

2. If you get `command not found`, install `uv`:

   ```sh
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

### 42 lab setup (limited storage)

1. Clone the repository under `$HOME/goinfre`. This keeps the project and its `.venv` on `goinfre`.

2. Move the `uv` cache there too so cached downloads don’t use your regular home storage.

   ```sh
   export UV_CACHE_DIR="$HOME/goinfre/.uv_cache"
   export HF_HOME="/goinfre/.cache/huggingface"
   ```

### Run the project

From the project root:

1. Set up the Python environment and install the project dependencies:

   ```sh
   make install
   ```

2. Run the program with the default input files. Results are written to `data/output/function_calling_results.json`:

   ```sh
   make run
   ```

### Development commands

Run these commands from the project root once the corresponding Makefile targets are in place:

1. Run the program with the default input files in Python’s `pdb` debugger:

   ```sh
   make debug
   ```

2. Run Flake8 and check types with mypy using the project’s required flags:

   ```sh
   make lint
   ```

3. Run Flake8 and check types with `mypy --strict` (optional):

   ```sh
   make lint-strict
   ```

### How I set up this project (reference)

Here’s how I set up the project from scratch. You don’t need to repeat these steps.

1. Initialize a bare `uv` project targeting Python 3.10:

   ```sh
   uv init --bare --python 3.10
   ```

2. Add NumPy and Pydantic as runtime dependencies:

   ```sh
   uv add numpy pydantic
   ```

3. Add Flake8 and mypy as development dependencies:

   ```sh
   uv add --dev flake8 mypy
   ```