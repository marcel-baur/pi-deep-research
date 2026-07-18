#!/usr/bin/env python3
"""Dependency-free durable vault helper for the pi-deep-research skill."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path("research")
SOURCE_ID = re.compile(r"^S-(\d{4})\.md$")
CITATION = re.compile(r"\[?(S-\d{4})\]?")


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def clean(value: str) -> str:
    return " ".join(value.strip().split())


def ensure_vault() -> None:
    for directory in (ROOT / "sources", ROOT / "notes", ROOT / "reports"):
        directory.mkdir(parents=True, exist_ok=True)


def project_summary() -> dict[str, str] | None:
    """Return non-sensitive provenance for optional project context."""
    path = Path("PROJECT_SUMMARY.md")
    if not path.is_file():
        return None
    return {
        "path": path.as_posix(),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def command_init(args: argparse.Namespace) -> None:
    ensure_vault()
    state = ROOT / "state.json"
    payload = {"query": args.query, "mode": args.mode, "created_at": now()}
    summary = project_summary()
    if summary:
        payload["project_summary"] = summary
    if state.exists():
        existing = json.loads(state.read_text())
        if existing.get("query") != args.query:
            raise SystemExit("research/state.json already belongs to another query; archive it or use that query.")
        print("Vault already initialized:", ROOT)
        return
    state.write_text(json.dumps(payload, indent=2) + "\n")
    context = ""
    if summary:
        context = (
            "\n## Project context\n\n"
            f"- Loaded: `{summary['path']}`\n"
            f"- SHA-256: `{summary['sha256']}`\n"
            "- This file is project-supplied context, not independently verified evidence.\n"
        )
    (ROOT / "query.md").write_text(
        "# Canonical research question\n\n"
        f"> {args.query}\n\n"
        f"- Mode: {args.mode}\n- Created: {payload['created_at']}\n"
        "- Do not rewrite the quoted question; record scope assumptions in `notes/coverage.md`.\n"
        f"{context}"
    )
    print("Initialized", ROOT)


def next_id() -> str:
    values = []
    for path in (ROOT / "sources").glob("S-*.md"):
        match = SOURCE_ID.match(path.name)
        if match:
            values.append(int(match.group(1)))
    return f"S-{(max(values, default=0) + 1):04d}"


def command_add_source(args: argparse.Namespace) -> None:
    ensure_vault()
    if args.file:
        body = Path(args.file).read_text(errors="replace")
    else:
        body = sys.stdin.read()
    if not body.strip():
        raise SystemExit("Source body is empty. Supply --file or pipe fetched/extracted text on stdin.")
    url = args.url.strip()
    if not urlparse(url).scheme:
        raise SystemExit("--url must be an absolute URL")
    for path in (ROOT / "sources").glob("S-*.md"):
        if f"url: {quote(url)}" in path.read_text(errors="replace"):
            print("Source already stored:", path.stem)
            return
    source_id = next_id()
    provenance = f"suggested_by: {quote(args.suggested_by)}\n" if args.suggested_by else ""
    frontmatter = (
        "---\n"
        f"id: {source_id}\n"
        f"title: {quote(clean(args.title))}\n"
        f"url: {quote(url)}\n"
        f"publisher: {quote(clean(args.publisher or urlparse(url).netloc))}\n"
        f"published: {quote(args.published or 'unknown')}\n"
        f"type: {quote(args.type)}\n"
        f"retrieved_at: {quote(now())}\n"
        f"{provenance}"
        "---\n\n"
        f"# {source_id}: {clean(args.title)}\n\n"
        "## Captured content\n\n"
    )
    path = ROOT / "sources" / f"{source_id}.md"
    path.write_text(frontmatter + body.rstrip() + "\n")
    print(f"Stored {source_id}: {path}")


def source_ids() -> set[str]:
    return {path.stem for path in (ROOT / "sources").glob("S-*.md") if SOURCE_ID.match(path.name)}


def command_status(_: argparse.Namespace) -> None:
    if not ROOT.exists():
        raise SystemExit("No research vault in this directory. Run init first.")
    state = json.loads((ROOT / "state.json").read_text()) if (ROOT / "state.json").exists() else {}
    reports = list((ROOT / "reports").glob("*.md")) if (ROOT / "reports").exists() else []
    print(f"Vault: {ROOT.resolve()}")
    print(f"Mode: {state.get('mode', 'unknown')}")
    print(f"Question: {state.get('query', 'unknown')}")
    summary = state.get("project_summary")
    if summary:
        print(f"Project context: {summary.get('path', 'PROJECT_SUMMARY.md')} ({summary.get('sha256', 'unknown')})")
    else:
        print("Project context: none")
    print(f"Sources: {len(source_ids())}; notes: {len(list((ROOT / 'notes').glob('*.md')))}; reports: {len(reports)}")


def command_lint(args: argparse.Namespace) -> None:
    report = Path(args.report)
    if not report.exists():
        raise SystemExit(f"Report not found: {report}")
    known = source_ids()
    text = report.read_text(errors="replace")
    cited = set(CITATION.findall(text))
    missing = sorted(cited - known)
    errors: list[str] = []
    warnings: list[str] = []
    if missing:
        errors.append("Unknown citation IDs: " + ", ".join(missing))
    if not cited:
        errors.append("No inline [S-0001] citations found.")
    if "## Sources" not in text and "# Sources" not in text:
        warnings.append("No Sources section found.")
    for source_id in sorted(cited & known):
        body = (ROOT / "sources" / f"{source_id}.md").read_text(errors="replace")
        if "url: " not in body or "retrieved_at: " not in body:
            errors.append(f"{source_id} lacks required provenance.")
    for message in warnings:
        print("WARNING:", message)
    for message in errors:
        print("ERROR:", message)
    print(f"Checked {report}: {len(cited)} cited IDs, {len(known)} stored sources.")
    if errors:
        raise SystemExit(1)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Initialize a project-local research vault")
    init.add_argument("--query", required=True)
    init.add_argument("--mode", choices=("light", "full"), default="full")
    init.set_defaults(func=command_init)
    add = commands.add_parser("add-source", help="Save fetched/extracted source text")
    add.add_argument("--url", required=True)
    add.add_argument("--title", required=True)
    add.add_argument("--publisher")
    add.add_argument("--published")
    add.add_argument("--type", default="analysis")
    add.add_argument("--suggested-by")
    add.add_argument("--file")
    add.set_defaults(func=command_add_source)
    status = commands.add_parser("status", help="Show vault counts")
    status.set_defaults(func=command_status)
    lint = commands.add_parser("lint", help="Check report citations and source provenance")
    lint.add_argument("--report", required=True)
    lint.set_defaults(func=command_lint)
    return p


if __name__ == "__main__":
    args = parser().parse_args()
    args.func(args)
