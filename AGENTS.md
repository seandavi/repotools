# AGENTS.md

repotools: a Python CLI (uv, ruff, pyright) that checks repositories against
standards and manages templates. See README.md and CONTRIBUTING.md.

- **Run `just check` before every push.** CI runs the same command.
- **Checks are mechanical.** One fact per check, stable ID, no judgment calls.
- **Never print or write credentials.** `gh` supplies auth; don't echo tokens.
- **Allowed without asking:** branches, PRs, merging a PR once CI is green, filing
  issues. **Ask first:** changing settings on repositories other than this one,
  and anything that writes to more than one repository.
