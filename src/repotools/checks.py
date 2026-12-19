"""The standards, one mechanical check each.

A check takes a `Repo` and returns a `Result`. `Repo` fetches lazily and caches, so checks
that share a GitHub response cost one request. Tests pass a fake `fetch`.
"""

import base64
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

Fetch = Callable[[str], Any | None]


@dataclass
class Result:
    id: str
    ok: bool | None  # None: couldn't be determined (e.g. no API access)
    detail: str = ""


@dataclass
class Repo:
    full_name: str
    fetch: Fetch
    _cache: dict[str, Any] = field(default_factory=dict)

    def get(self, path: str) -> Any | None:
        if path not in self._cache:
            self._cache[path] = self.fetch(f"repos/{self.full_name}/{path}".rstrip("/"))
        return self._cache[path]

    @cached_property
    def meta(self) -> dict[str, Any]:
        meta = self.get("")
        if meta is None:
            raise LookupError(f"{self.full_name}: repository not found")
        return meta

    @property
    def branch(self) -> str:
        return self.meta["default_branch"]

    def file(self, path: str) -> str | None:
        got = self.get(f"contents/{path}?ref={self.branch}")
        if not isinstance(got, dict) or got.get("type") != "file":
            return None
        return base64.b64decode(got["content"]).decode(errors="replace")


def required_checks(repo: Repo) -> Result:
    rid = "merge.required-checks"
    contexts: list[str] = []
    protection = repo.get(f"branches/{repo.branch}/protection")
    if protection:
        rsc = protection.get("required_status_checks") or {}
        contexts += rsc.get("contexts") or [c["context"] for c in rsc.get("checks", [])]
    for rule in repo.get(f"rules/branches/{repo.branch}") or []:
        if rule.get("type") == "required_status_checks":
            checks = rule.get("parameters", {}).get("required_status_checks", [])
            contexts += [c["context"] for c in checks]
    if contexts:
        return Result(rid, True, ", ".join(sorted(set(contexts))))
    return Result(rid, False, f"no required status checks on {repo.branch}")


def delete_branch_on_merge(repo: Repo) -> Result:
    ok = bool(repo.meta.get("delete_branch_on_merge"))
    return Result("merge.delete-branch-on-merge", ok, "" if ok else "setting is off")


def ci_present(repo: Repo) -> Result:
    workflows = (repo.get("actions/workflows") or {}).get("workflows", [])
    active = [
        w["path"]
        for w in workflows
        if w.get("state") == "active" and w["path"].startswith(".github/workflows/")
    ]
    if active:
        return Result("ci.present", True, f"{len(active)} active workflow(s)")
    return Result("ci.present", False, "no active GitHub Actions workflows")


def ci_green(repo: Repo) -> Result:
    """The latest completed run of each workflow on the default branch succeeded."""
    rid = "ci.green"
    runs = (repo.get(f"actions/runs?branch={repo.branch}&status=completed&per_page=50") or {}).get(
        "workflow_runs", []
    )
    latest: dict[int, dict[str, Any]] = {}
    # ponytail: newest 50 runs only; a workflow that last ran before them is not seen.
    for run in runs:  # newest first, so the first seen per workflow is its latest
        if run.get("event") == "dynamic":  # GitHub-managed runs (Dependabot, Pages, CodeQL)
            continue
        latest.setdefault(run["workflow_id"], run)
    if not latest:
        return Result(rid, None, f"no completed runs on {repo.branch}")
    bad = [r["name"] for r in latest.values() if r["conclusion"] not in ("success", "skipped")]
    if bad:
        return Result(rid, False, "failing: " + ", ".join(sorted(bad)))
    return Result(rid, True, f"{len(latest)} workflow(s) green")


RECIPE = re.compile(r"^@?check\b[^:\n]*:(?!=)", re.MULTILINE)


def justfile_check(repo: Repo) -> Result:
    rid = "task.just-check"
    for name in ("justfile", "Justfile", ".justfile"):
        text = repo.file(name)
        if text is not None:
            if RECIPE.search(text):
                return Result(rid, True)
            return Result(rid, False, f"{name} has no `check` recipe")
    return Result(rid, False, "no justfile")


CHECKS: list[Callable[[Repo], Result]] = [
    required_checks,
    delete_branch_on_merge,
    ci_present,
    ci_green,
    justfile_check,
]


def run(repo: Repo) -> list[Result]:
    results = []
    for check in CHECKS:
        try:
            results.append(check(repo))
        except LookupError:
            raise
        except Exception as e:  # one broken check must not hide the others
            results.append(Result(check.__name__, None, f"error: {e}"))
    return results
