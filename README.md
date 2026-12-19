# repotools

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

One CLI for keeping many repositories to the same standards: templates for new
repos, checks that report where an existing repo falls short, and a way to roll
a standards change out to the repos that already exist.

> **Status: early.** The design is settled; the code is starting with `check` and
> `audit`. Expect breaking changes.

## Why

Standards written down as prose (in agent instructions, memories, or a wiki) get
applied differently by every person and agent that reads them, and they only
reach new repos. repotools makes each standard a check that gives the same
answer every time, from a person, an agent, CI or a timer, and it keeps
templates and checks in one place so they change together.

## Commands (planned)

| Command | What it does |
|---|---|
| `repotools check [--fix]` | Check one repo against the standards; JSON output for CI and agents |
| `repotools audit` | Run `check` read-only across every repo an account owns, with a summary table |
| `repotools new <stack> <name>` | Create a repo from a template, apply settings, then `check` |
| `repotools update` | Pull template changes into an existing repo (`copier update`) and open a PR |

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
