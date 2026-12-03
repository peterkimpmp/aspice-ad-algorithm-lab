#!/usr/bin/env python3
"""Bidirectional traceability check for the ASPICE-lite work products.

What it checks (ASPICE 4.0 asks for traceability *and* consistency between
work products — this script is the cheapest evidence that you kept both):

  T1  every ID is declared once (no duplicates)
  T2  every derived item has an existing parent of the right type
        SYS <- STK or SG     (system requirement from a stakeholder need or a safety goal)
        SWR / MLR / DAT <- SYS
        TC  <- SG or SYS     (SOTIF triggering condition)
        SCN <- TC or SYS     (test scenario, ISO 34502 style)
  T3  every SWR / MLR / SCN is verified by at least one test
  T4  every ID a test or a requirement points to actually exists (no dangling links)

ID types: STK stakeholder need (SYS.1) · SG safety goal (HARA) · SYS system
requirement (SYS.2) · SWR software requirement (SWE.1) · MLR ML requirement
(MLE.1) · DAT ML data requirement (MLE.1/SUP.11) · TC triggering condition
(ISO 21448) · SCN scenario (ISO 34502).

Links prove traceability, not consistency: ASPICE 4.x states that the existence
of links does not by itself mean the linked content agrees. Consistency is
checked by a person in every PR (see the PR template).

Declaring a requirement (in any Markdown file under aspice/ or stages/).
IDs are a type prefix plus three or more digits; the ID must open a level 2–4
heading (backticks or bold around it are fine):

    ### SWR-003 — Pure-pursuit lateral controller
    Derived from: SYS-002
    The controller shall keep cross-track error below 0.3 m on the S1 track.

Linking a test (anywhere under tests/):

    @pytest.mark.req("SWR-003")
    def test_cross_track_error_below_limit(): ...

or a comment / docstring line ``Verifies: SWR-003, SWR-004``.
Commented-out markers do not count (markers are read with ``ast``). A test file
that only *mentions* IDs as fixtures opts out with its own comment line
``# trace-check: ignore-file``.

Fenced code blocks and HTML comments are ignored, so templates can show the
format without declaring anything.

Usage:
    python tools/trace_check.py            # report, exit 0 unless T1/T4 errors
    python tools/trace_check.py --strict   # T2/T3 gaps also fail (use from Stage 1)
    python tools/trace_check.py --write aspice/trace-matrix.md
"""
from __future__ import annotations

import argparse
import ast
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PREFIXES = ("STK", "SG", "SYS", "SWR", "MLR", "DAT", "TC", "SCN")
ID_RE = r"\b(?:STK|SG|SYS|SWR|MLR|DAT|TC|SCN)-\d{3,}\b"
ANY_ID_RE = re.compile(ID_RE)
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
DECL_TEXT_RE = re.compile(rf"^[`*_]*({ID_RE})[`*_]*\s*[—:\-]?\s*(.*)$")
CLOSING_HASHES_RE = re.compile(r"(?:[ \t]+#+)?[ \t]*$")
PARENT_RE = re.compile(r"^ {0,3}(?:[-*+][ \t]+)?Derived from:\s*(.+)$", re.IGNORECASE)
VERIFIES_RE = re.compile(rf"Verifies:\s*((?:{ID_RE})(?:\s*,\s*{ID_RE})*)")
MARK_FALLBACK_RE = re.compile(r"mark\.req\(([^)]*)\)")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
# The marker must be its own comment line; the string is split so this file never matches itself.
IGNORE_RE = re.compile(r"^[ \t]*# trace-check: " + "ignore-file" + r"\b", re.MULTILINE)

PARENT_OF = {
    "SYS": ("STK", "SG"),
    "SWR": ("SYS",),
    "MLR": ("SYS",),
    "DAT": ("SYS",),
    "TC": ("SG", "SYS"),
    "SCN": ("TC", "SYS"),
}
NEEDS_TEST = ("SWR", "MLR", "SCN")


@dataclass
class Requirement:
    rid: str
    title: str
    source: str
    parents: list[str] = field(default_factory=list)
    tests: list[str] = field(default_factory=list)


@dataclass
class Report:
    reqs: dict[str, Requirement]
    errors: list[str]
    gaps: list[str]


def _read(path: Path, root: Path, errors: list[str]) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.append(f"T0 {path.relative_to(root)} is not UTF-8 — save it as UTF-8")
        return None
    return text[1:] if text.startswith("﻿") else text


def _drop_comments(line: str, in_comment: bool) -> tuple[str, bool]:
    """Remove HTML-comment parts of one line; delimiters inside `inline code` do not count."""
    out: list[str] = []
    i = 0
    while i < len(line):
        if in_comment:
            j = line.find("-->", i)
            if j < 0:
                return "".join(out), True
            i, in_comment = j + 3, False
            continue
        masked = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line[i:])
        j = masked.find("<!--")
        if j < 0:
            out.append(line[i:])
            break
        out.append(line[i : i + j])
        i, in_comment = i + j + 4, True
    return "".join(out), in_comment


def _visible_lines(text: str) -> list[str]:
    """Lines as a reader sees them: fenced code and HTML comments blanked, numbering kept."""
    out: list[str] = []
    fence: re.Pattern[str] | None = None
    in_comment = False
    for line in text.splitlines():
        if fence is not None:
            if fence.match(line):
                fence = None
            out.append("")
            continue
        if not in_comment:
            m = FENCE_OPEN_RE.match(line)
            if m:
                ch, n = m.group(1)[0], len(m.group(1))
                fence = re.compile(rf"^ {{0,3}}{re.escape(ch)}{{{n},}}[ \t]*$")
                out.append("")
                continue
        visible, in_comment = _drop_comments(line, in_comment)
        out.append(visible)
    return out


def _declaration(heading_text: str) -> tuple[str, str] | None:
    m = DECL_TEXT_RE.match(CLOSING_HASHES_RE.sub("", heading_text))
    return (m.group(1), m.group(2).strip()) if m else None


def collect_requirements(root: Path, dirs: tuple[str, ...]) -> tuple[dict[str, Requirement], list[str]]:
    reqs: dict[str, Requirement] = {}
    errors: list[str] = []
    for d in dirs:
        base = root / d
        if not base.exists():
            continue
        for md in sorted(base.rglob("*.md")):
            text = _read(md, root, errors)
            if text is None:
                continue
            rel = str(md.relative_to(root))
            current: Requirement | None = None
            level = 0
            for line in _visible_lines(text):
                h = HEADING_RE.match(line)
                if h:
                    lvl = len(h.group(1))
                    decl = _declaration(h.group(2) or "") if 2 <= lvl <= 4 else None
                    if decl:
                        rid, title = decl
                        if rid in reqs:
                            errors.append(f"T1 duplicate {rid}: {reqs[rid].source} and {rel}")
                        current, level = Requirement(rid, title, rel), lvl
                        reqs.setdefault(rid, current)
                    elif current is not None and lvl <= level:
                        current = None  # a sibling or higher heading ends the item; deeper ones belong to it
                    continue
                p = PARENT_RE.match(line)
                if p and current is not None:
                    current.parents.extend(ANY_ID_RE.findall(p.group(1)))
    return reqs, errors


def _marker_ids(text: str) -> set[str]:
    """IDs passed to pytest.mark.req(...) — parsed with ast, so commented-out markers do not count."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        code_lines = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("#"))
        return {i for args in MARK_FALLBACK_RE.findall(code_lines) for i in ANY_ID_RE.findall(args)}
    ids: set[str] = set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "req"):
            continue
        owner = node.func.value
        if (isinstance(owner, ast.Attribute) and owner.attr == "mark") or (
            isinstance(owner, ast.Name) and owner.id == "mark"
        ):
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    ids.update(ANY_ID_RE.findall(arg.value))
    return ids


def collect_test_links(root: Path, test_dir: str) -> tuple[dict[str, list[str]], list[str]]:
    links: dict[str, list[str]] = {}
    errors: list[str] = []
    base = root / test_dir
    if not base.exists():
        return links, errors
    for py in sorted(base.rglob("*.py")):
        text = _read(py, root, errors)
        if text is None or IGNORE_RE.search(text):
            continue
        found = _marker_ids(text)
        for group in VERIFIES_RE.findall(text):
            found.update(ANY_ID_RE.findall(group))
        for rid in found:
            links.setdefault(rid, []).append(str(py.relative_to(root)))
    return links, errors


def check(root: Path, req_dirs: tuple[str, ...] = ("aspice", "stages"), test_dir: str = "tests") -> Report:
    reqs, errors = collect_requirements(root, req_dirs)
    gaps: list[str] = []
    links, read_errors = collect_test_links(root, test_dir)
    errors.extend(read_errors)
    for rid, files in links.items():
        if rid not in reqs:
            errors.append(f"T4 dangling test link {rid} in {', '.join(files)}")
            continue
        reqs[rid].tests.extend(files)
    for r in reqs.values():
        prefix = r.rid.split("-")[0]
        for parent in r.parents:
            if parent not in reqs:
                errors.append(f"T4 dangling parent {parent} in {r.rid} ({r.source})")
        allowed = PARENT_OF.get(prefix)
        if allowed and not any(p.split("-")[0] in allowed and p in reqs for p in r.parents):
            gaps.append(f"T2 {r.rid} has no parent of type {'/'.join(allowed)} ({r.source})")
        if prefix in NEEDS_TEST and not r.tests:
            gaps.append(f"T3 {r.rid} has no verifying test ({r.source})")
    return Report(reqs, errors, gaps)


def render_matrix(report: Report) -> str:
    lines = [
        "# Traceability matrix",
        "",
        "<!-- generated by tools/trace_check.py --write; do not edit by hand -->",
        "",
        "| ID | Title | Derived from | Verified by | Source |",
        "|---|---|---|---|---|",
    ]
    for rid in sorted(report.reqs, key=lambda x: (PREFIXES.index(x.split("-")[0]), x)):
        r = report.reqs[rid]
        tests = "<br>".join(sorted(set(r.tests))) or "—"
        title = r.title.replace("|", "\\|")
        lines.append(f"| {r.rid} | {title} | {', '.join(r.parents) or '—'} | {tests} | {r.source} |")
    lines += ["", f"Requirements: {len(report.reqs)} · errors: {len(report.errors)} · gaps: {len(report.gaps)}", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parents[1], type=Path)
    ap.add_argument("--strict", action="store_true", help="T2/T3 gaps also fail")
    ap.add_argument("--write", metavar="PATH", help="write a Markdown trace matrix")
    args = ap.parse_args(argv)

    report = check(args.root)
    by_type: dict[str, int] = {}
    for rid in report.reqs:
        by_type[rid.split("-")[0]] = by_type.get(rid.split("-")[0], 0) + 1
    summary = " ".join(f"{p}={by_type.get(p, 0)}" for p in PREFIXES)
    print(f"trace_check: {len(report.reqs)} requirements ({summary})")
    for e in report.errors:
        print(f"ERROR {e}")
    for g in report.gaps:
        print(f"{'ERROR' if args.strict else 'GAP  '} {g}")
    if args.write:
        out = Path(args.write)
        if not out.is_absolute():
            out = args.root / out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_matrix(report), encoding="utf-8")
        print(f"wrote {args.write}")
    failed = bool(report.errors) or (args.strict and bool(report.gaps))
    print("result: FAIL" if failed else "result: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
