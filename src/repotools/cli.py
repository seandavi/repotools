"""repotools command line."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from datetime import UTC, datetime, timedelta

from repotools import checks, github

MARK = {True: "✓", False: "✗", None: "?"}


def current_repo() -> str:
    out = subprocess.run(
        ["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
        capture_output=True, text=True,
    )  # fmt: skip
    if out.returncode != 0:
        sys.exit("not in a GitHub repository; pass OWNER/REPO")
    return out.stdout.strip()


def check_one(full_name: str) -> list[checks.Result]:
    return checks.run(checks.Repo(full_name, github.api))


def cmd_check(args: argparse.Namespace) -> int:
    name = args.repo or current_repo()
    results = check_one(name)
    if args.json:
        print(json.dumps({"repo": name, "results": [asdict(r) for r in results]}, indent=2))
    else:
        for r in results:
            print(f"{MARK[r.ok]} {r.id:30} {r.detail}")
    return 0 if all(r.ok is not False for r in results) else 1


def cmd_audit(args: argparse.Namespace) -> int:
    since = (datetime.now(UTC) - timedelta(days=args.days)).isoformat() if args.days else ""
    repos = [
        r["nameWithOwner"]
        for r in github.list_repos(args.owner)
        if not r["isArchived"] and (args.forks or not r["isFork"]) and r["pushedAt"] >= since
    ]

    def safe(name: str) -> dict:
        try:
            return {"repo": name, "results": [asdict(r) for r in check_one(name)]}
        except Exception as e:
            return {"repo": name, "error": str(e)}

    with ThreadPoolExecutor(max_workers=8) as pool:
        report = list(pool.map(safe, repos))

    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    fails: Counter[str] = Counter()
    for entry in report:
        failing = [r["id"] for r in entry.get("results", []) if r["ok"] is False]
        fails.update(failing)
        status = entry.get("error") or (", ".join(failing) if failing else "ok")
        print(f"{entry['repo']:50} {status}")
    print(f"\n{len(report)} repos")
    for rid, n in fails.most_common():
        print(f"  {n:4} failing {rid}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="repotools")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check", help="check one repository against the standards")
    p.add_argument("repo", nargs="?", help="OWNER/REPO (default: the current repo)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("audit", help="check every repository an owner has, read-only")
    p.add_argument("--owner", required=True)
    p.add_argument("--forks", action="store_true", help="include forks")
    p.add_argument("--days", type=int, help="only repos pushed in the last N days")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_audit)

    args = parser.parse_args()
    sys.exit(args.func(args))
