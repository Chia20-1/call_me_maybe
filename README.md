*This project has been created as part of the 42 curriculum by chilim.*

## Index
- [Description](#description)
- [Where Call Me Maybe fits in the LLM development lifecycle](#where-call-me-maybe-fits-in-the-llm-development-lifecycle)
- [How constrained decoding works](#how-constrained-decoding-works)
- [How the program builds a function call](#how-the-program-builds-a-function-call)
- [How a prefix tree (Trie) limits function names](#how-a-prefix-tree-trie-limits-function-names)
- [Instructions](#instructions)
  - [Prerequisites](#prerequisites)
  - [42 lab setup (limited storage)](#42-lab-setup-limited-storage)
  - [Run the project](#run-the-project)
  - [Development commands](#development-commands)
  - [How I set up this project (reference)](#how-i-set-up-this-project-reference)
- [Design decisions](#design-decisions)
- [Performance analysis](#performance-analysis)
- [Challenges faced](#challenges-faced)
  - [The model calculated the answer](#the-model-calculated-the-answer)
  - [One token contained several characters](#one-token-contained-several-characters)
- [Testing strategy](#testing-strategy)
- [Resources](#resources)
- [AI Usage](#ai-usage)

## Description

Call Me Maybe is a Python program that runs from the command line.
Its purpose is to convert a request in natural language into a function call.

The program reads two JSON files. One file contains the function definitions.
The other file contains the requests.

For each request, the Qwen3-0.6B language model selects a function and
gets the argument values from the request. The program uses **constrained
decoding** to limit the model's choices. The model can select only a
function from the first file. Each argument must have the type that the
function definition specifies.

The program writes the function calls to a JSON file. It does not run the
functions. For example, the request "Double the number 7." gives this entry in the
output array.

```json
{
  "prompt": "Double the number 7.",
  "name": "fn_double",
  "parameters": {"n": 7}
}
```

## Where Call Me Maybe fits in the LLM development lifecycle

Call Me Maybe runs during **inference**. Inference is the process in which a trained language model uses its learned parameters to predict the next token without changing its weights. During inference, the program applies constrained decoding to restrict token selection. 

![A simplified overview of the LLM lifecycle with Call Me Maybe highlighted in green at inference.](asset/llm-lifecycle.png)

## How constrained decoding works

Constrained decoding restricts the tokens that the model can select during generation. At each step, the decoder excludes tokens that violate the specified rules. This ensures that the generated output follows the required structure and data types.

![During inference, Qwen scores possible next tokens. The decoder selects the highest-scoring allowed token and repeats until the function call is complete.](asset/constrained-decoding.png)

The `choose()` function uses **constrained greedy decoding**. When several
token IDs are valid, it compares only their logits and selects the ID
with the highest score.

```python
token_id = max(allowed, key=logits.__getitem__)
```

The `allowed` set excludes invalid token IDs from the comparison.
The function leaves the model's logits unchanged.

## How the program builds a function call

The `generate_response()` function in `src/generation.py` controls these steps.

1. **Prepare the prompt.** `build_prompt()` lists the available functions
   and adds the request. It also supplies the start of the assistant's
   reply, including `{"name": "`. This technique is called **assistant prefilling**. The intention is to reduce uncertainty about what the model should generate next.
2. **Select a function.** `choose()` converts each function name and its
   closing quote into token IDs. If all remaining names share the next
   token, `choose()` adds it directly. Otherwise, it gets token scores
   (logits) from Qwen and selects the allowed token with the highest score.
   It removes names that do not match and repeats until one name remains.
3. **Get the arguments.** Python adds each parameter name in the order
   given in the function definition. The decoder applies the rules below.
   Python adds each value to the prompt before it gets the next argument.
4. **Return the function call.** `generate_response()` returns a
   `FunctionCallOutput` object with the original request, the function
   name and the arguments.

| Parameter type | Rule |
| --- | --- |
| `boolean` | `choose()` accepts only `true` or `false`. |
| `integer` | `read_number()` accepts an optional minus sign followed by digits. |
| `number` | `read_number()` also permits one decimal point between digits. It does not accept exponents. |
| `string` | `read_string()` checks tokens from highest to lowest score. It accepts the first token that can extend or complete a JSON string. |

For numeric values, the decoder allows 64 steps after the sign decision.
For strings, it allows 128 tokens. If the decoder reaches a limit before
it completes a value, the program stops with an error.

These rules control the format of the call. Qwen can still select the
wrong function or copy the wrong value.

## How a prefix tree (Trie) limits function names

A **prefix** is the first part of a name. A **prefix tree**, also called
a **Trie**, stores names that share a prefix along the same path.
The path splits where the names differ.

In this example, three function names start with `fn`. Follow the solid
arrows from top to bottom and join the labels to read each name.

![Three paths from fn form fn_add_numbers, fn_subtract_numbers and fn_double. A dashed arrow marks _multiply as excluded.](asset/prefix-tree.png)

For example, after `fn_add`, only `fn_add_numbers` matches.
The dashed arrow shows a choice outside the tree. The decoder excludes
`_multiply` because no function in this example starts with `fn_multiply`.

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

2. Run the program with the default input files. Results are written to `data/output/function_calls.json`.

   ```sh
   make run
   ```

### Development commands

Run the decoder tests without loading the model.

```sh
uv run python -m unittest discover -s test -v
```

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

4. Copy the supplied `llm_sdk` directory to the project root, next to `src`.
   Open `pyproject.toml` and manually add `"llm-sdk"` to the existing
   `dependencies` list under `[project]`. Add the `[tool.uv.sources]`
   section to tell `uv` where to find the local SDK.

   ```toml
   dependencies = [
       "numpy>=2.2.6",
       "pydantic>=2.14.4",
       "llm-sdk",
   ]

   [tool.uv.sources]
   llm-sdk = { path = "llm_sdk" }
   ```

   Save the file and run this command from the project root to install the SDK.

   ```sh
   uv sync
   ```

## Design decisions

- Python writes the JSON keys and punctuation. This prevents the model
  from adding extra fields or omitting a required argument.
- The decoder reads the function names and parameter types from the input
  file. A change to the list of functions requires no change to the code.
- The decoder asks Qwen for scores only when it has a choice. If all
  function names start with the same token, the decoder adds that token
  directly. This saves one model call.

## Performance analysis

A test on Windows used Qwen3-0.6B with the eight requests in
`data/input/function_calling_tests.json`. The model files were already
on the computer.

| Measurement | Result |
| --- | --- |
| Correct function and argument values | 8 of 8 |
| Calls with all required keys and correct types | 8 of 8 |
| Total time from program start to exit | 66 seconds |

The output file contained one valid JSON array. These results apply to
this small set of requests. A call can have the correct format and still
contain an incorrect value.

## Challenges faced

### The model calculated the answer

For the request "What is 2.55 plus 4.15?", the model gave the sum and
repeated its answer. The program now starts the JSON response and limits
the first choice to the available function names. The decoder then gets
the two arguments, `2.55` and `4.15`.

### One token contained several characters

The decoder initially read `-3.25` as `3.25`. Qwen can put the space and
the minus sign in one token. The decoder now lets Qwen choose between a
space and a space with a minus sign.

Qwen can also put both quotes of an empty string and a comma in one token.
The string decoder checks the full token and keeps only the string value.

## Testing strategy

The unit tests used a simulated model to give invalid tokens higher scores
than valid tokens. This made it possible to check that the decoder rejected
invalid choices. All seven tests passed during development.

The full program tests used Qwen3-0.6B. The checks for each request were
as follows.

1. Read the output file with a JSON parser.
2. Check that each request has one result in the original order.
3. Compare the prompt, function name and argument values with the expected
   result.
4. Compare the argument names and types with the function definition.
   Check that the result contains no extra keys.

Eight additional requests tested both Boolean values, negative and positive
decimals, multiple arguments, a function with no arguments, an empty string
and a string with quotation marks. All eight calls matched the expected
results.

## Resources

- [Deep Dive into LLMs like ChatGPT](https://www.youtube.com/watch?v=7xTGNNLPyMI&t=11715s) describe the stages of LLM development and explains concepts like tokenization, logits, and inference
- [Tiktokenizer](https://tiktokenizer.vercel.app/) shows how a tokenizer
  splits text into tokens.
- [Qwen3-0.6B model card](https://huggingface.co/Qwen/Qwen3-0.6B) describes
  the model and its chat format.
- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) specifies the rules
  for JSON numbers, strings and escape sequences.
- [Python JSON documentation](https://docs.python.org/3/library/json.html)
  explains how to read and write JSON data.

## AI Usage

AI was used as a writing and learning assistant. It helped with:
- Improving the wording and grammar of the README and documentation.
- Refining PEP 257 docstrings.
- Creating the README diagrams that show the LLM lifecycle, constrained decoding and a prefix tree.

All AI-generated content was reviewed, understood, tested where applicable, and modified before being incorporated into the project.

