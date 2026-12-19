import base64

from repotools import checks

NAME = "o/r"


def repo(**responses):
    """A Repo whose API answers come from `responses`, keyed by path after repos/o/r/."""
    base = {"": {"default_branch": "main", "delete_branch_on_merge": True}}
    base.update(responses)
    return checks.Repo(NAME, lambda path: base.get(path.removeprefix(f"repos/{NAME}").lstrip("/")))


def b64(text):
    return {"type": "file", "content": base64.b64encode(text.encode()).decode()}


def test_required_checks_from_classic_protection():
    r = repo(**{"branches/main/protection": {"required_status_checks": {"contexts": ["test"]}}})
    assert checks.required_checks(r).ok is True


def test_required_checks_from_ruleset():
    rules = [{"type": "required_status_checks",
              "parameters": {"required_status_checks": [{"context": "ci"}]}}]  # fmt: skip
    res = checks.required_checks(repo(**{"rules/branches/main": rules}))
    assert res.ok is True and res.detail == "ci"


def test_required_checks_missing():
    rules = [{"type": "pull_request"}]
    assert checks.required_checks(repo(**{"rules/branches/main": rules})).ok is False


def test_ci_green_uses_latest_run_per_workflow():
    runs = {"workflow_runs": [
        {"workflow_id": 1, "name": "test", "conclusion": "success"},
        {"workflow_id": 2, "name": "docs", "conclusion": "failure"},
        {"workflow_id": 1, "name": "test", "conclusion": "failure"},  # older, ignored
        {"workflow_id": 3, "name": "dependabot", "conclusion": "failure", "event": "dynamic"},
    ]}  # fmt: skip
    res = checks.ci_green(repo(**{"actions/runs?branch=main&status=completed&per_page=50": runs}))
    assert res.ok is False and res.detail == "failing: docs"


def test_ci_green_unknown_without_runs():
    assert checks.ci_green(repo()).ok is None


def test_justfile_check_recipe():
    ok = repo(**{"contents/justfile?ref=main": b64("fmt:\n  x\n\ncheck: fmt\n  y\n")})
    assert checks.justfile_check(ok).ok is True
    assignment_only = repo(**{"contents/justfile?ref=main": b64("check := 'no'\n")})
    assert checks.justfile_check(assignment_only).ok is False
    assert checks.justfile_check(repo()).detail == "no justfile"


def test_one_broken_check_does_not_hide_others(monkeypatch):
    def boom(_):
        raise ValueError("bad")

    monkeypatch.setattr(checks, "CHECKS", [boom, checks.delete_branch_on_merge])
    results = checks.run(repo())
    assert [r.ok for r in results] == [None, True]
