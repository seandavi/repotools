# repotools

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

One CLI for keeping many repositories to the same standards: templates for new
repos, checks that report where an existing repo falls short, and a way to roll
a standards change out to the repos that already exist.

> **Status: early.** `check` and `audit` work; `new` and `update` are next.
> Expect breaking changes.

## Why

Standards written down as prose (in agent instructions, memories, or a wiki) get
applied differently by every person and agent that reads them, and they only
reach new repos. repotools makes each standard a check that gives the same
answer every time, from a person, an agent, CI or a timer, and it keeps
templates and checks in one place so they change together.

## Usage

```sh
repotools check                      # the repo you're in
repotools check seandavi/omicidx --json
repotools audit --owner seandavi --days 60   # repos pushed in the last 60 days
```

`check` exits 1 when a check fails, so it can gate CI. A check that can't be
determined (no completed CI runs, say) shows `?` and doesn't fail.

## Checks

| ID | Passes when |
|---|---|
| `merge.required-checks` | The default branch requires at least one status check (branch protection or a ruleset) |
| `merge.delete-branch-on-merge` | Merged branches are deleted automatically |
| `ci.present` | At least one active workflow in `.github/workflows/` |
| `ci.green` | The latest completed run of each workflow on the default branch succeeded |
| `task.just-check` | A justfile with a `check` recipe, so local and CI checks are one command |

## Commands

| Command | What it does |
|---|---|
| `repotools check [--fix]` | Check one repo against the standards; JSON output for CI and agents |
| `repotools audit` | Run `check` read-only across every repo an account owns, with a summary table |
| `repotools new <stack> <name>` (planned) | Create a repo from a template, apply settings, then `check` |
| `repotools update` (planned) | Pull template changes into an existing repo (`copier update`) and open a PR |

## Built on

- [copier](https://copier.readthedocs.io/) for templates, because `copier update`
  carries template changes into repos created from them.
- [pre-commit](https://pre-commit.com/)-format hook configs, shipped by the templates.
- [`gh`](https://cli.github.com/) for repository settings and rulesets.

## Install

```sh
uv tool install git+https://github.com/seandavi/repotools
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). This project follows a
[code of conduct](CODE_OF_CONDUCT.md). Report security problems privately
([SECURITY.md](SECURITY.md)).

## License

[MIT](LICENSE).
