# Contributing

Issues and pull requests are welcome. For anything bigger than a small fix, open
an issue first so we can agree on the approach.

## A good change

- **One standard, one check.** A check reports a single, mechanically verifiable
  fact about a repo, with a stable ID and a short reason when it fails. Anything
  that needs judgment belongs in a skill or a review, not in `check`.
- **`--fix` only when it's safe.** A fix must be idempotent and must never delete
  or overwrite work. When it can't be safe, report instead.
- **Templates and checks change together.** If a check starts requiring a file,
  the templates that should provide it change in the same pull request.
- **Tests** cover new check logic.

## Development

The project uses [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/):

```sh
just check   # lint, type-check and test, the same as CI
just fmt     # format
```

## Commits and pull requests

- American English in code, docs and commit messages.
- Link the issue in the pull request (`Closes #N`).
- CI must pass before merge.
