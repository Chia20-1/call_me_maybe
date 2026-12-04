## Instructions

### Run the project

After cloning the repository, run this command from the project root:

```sh
make run
```


`make run` runs the `uv` target first to check for `uv` and install it if needed. Then it runs the `install` target to sync dependencies before starting the program. You don't need to run `make uv` or `make install` separately.

</details>

### Project initialization (reference only)

These commands show how to initialize the project from scratch. You don't need to run them after cloning.

```sh
uv init --bare --python 3.10
uv add numpy pydantic
uv add --dev flake8 mypy
```