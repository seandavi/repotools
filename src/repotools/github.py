"""The one place repotools talks to GitHub: `gh api`, so auth is whatever `gh` has."""

import json
import subprocess
from typing import Any


class GitHubError(RuntimeError):
    pass


def api(path: str) -> Any | None:
    """GET `path` from the GitHub API. Returns None on 404, raises GitHubError otherwise."""
    proc = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if proc.returncode == 0:
        return json.loads(proc.stdout) if proc.stdout.strip() else None
    if "(HTTP 404)" in proc.stderr:
        return None
    raise GitHubError(f"gh api {path}: {proc.stderr.strip().splitlines()[-1:]}")


def list_repos(owner: str) -> list[dict[str, Any]]:
    """Every repository `owner` has, with the fields audit filters on."""
    proc = subprocess.run(
        ["gh", "repo", "list", owner, "--limit", "2000", "--json",
         "nameWithOwner,isArchived,isFork,pushedAt"],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    return json.loads(proc.stdout)
