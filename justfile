# Lint, type-check and test: the same as CI.
check:
    uv run ruff format --check .
    uv run ruff check .
    uv run pyright
    uv run pytest -q

# Format and apply safe lint fixes.
fmt:
    uv run ruff format .
    uv run ruff check --fix .
