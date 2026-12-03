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

Declaring a requirement (in any Markdown file under aspice/ or stages/):

    ### SWR-003 — Pure-pursuit lateral controller
    Derived from: SYS-002
    The controller shall keep cross-track error below 0.3 m on the S1 track.

Linking a test (anywhere under tests/):

    @pytest.mark.req("SWR-003")
    def test_cross_track_error_below_limit(): ...

or a comment / docstring line ``Verifies: SWR-003, SWR-004``.
A test file that only *mentions* IDs as fixtures opts out with the line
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
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PREFIXES = ("STK", "SG", "SYS", "SWR", "MLR", "DAT", "TC", "SCN")
ID_RE = r"(?:STK|SG|SYS|SWR|MLR|DAT|TC|SCN)-\d{3}"
DECL_RE = re.compile(rf"^#{{2,4}}\s+({ID_RE})\b\s*[—:\-]?\s*(.*)$")
PARENT_RE = re.compile(r"^\s*Derived from:\s*(.+)$", re.IGNORECASE)
VERIFIES_RE = re.compile(rf"Verifies:\s*((?:{ID_RE})(?:\s*,\s*{ID_RE})*)")
MARK_RE = re.compile(rf"mark\.req\(\s*['\"]({ID_RE})['\"]\s*\)")
ANY_ID_RE = re.compile(ID_RE)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
IGNORE_MARK = "# trace-check: " + "ignore-file"  # split so this file never matches itself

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


def _strip_comments_and_fences(text: str) -> list[str]:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    out, in_fence = [], False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        out.append("" if in_fence else line)
    return out


def collect_requirements(root: Path, dirs: tuple[str, ...]) -> tuple[dict[str, Requirement], list[str]]:
    reqs: dict[str, Requirement] = {}
    errors: list[str] = []
    for d in dirs:
        base = root / d
        if not base.exists():
            continue
        for md in sorted(base.rglob("*.md")):
            current: Requirement | None = None
            for line in _strip_comments_and_fences(md.read_text(encoding="utf-8")):
                m = DECL_RE.match(line)
                if m:
                    rid, title = m.group(1), m.group(2).strip()
                    rel = str(md.relative_to(root))
                    if rid in reqs:
                        errors.append(f"T1 duplicate {rid}: {reqs[rid].source} and {rel}")
                    current = Requirement(rid, title, rel)
                    reqs.setdefault(rid, current)
                    continue
                if line.startswith("#"):
                    current = None
                    continue
                p = PARENT_RE.match(line)
                if p and current is not None:
                    current.parents.extend(ANY_ID_RE.findall(p.group(1)))
    return reqs, errors


def collect_test_links(root: Path, test_dir: str) -> dict[str, list[str]]:
    links: dict[str, list[str]] = {}
    base = root / test_dir
    if not base.exists():
        return links
    for py in sorted(base.rglob("*.py")):
        text = py.read_text(encoding="utf-8")
        if IGNORE_MARK in text:
            continue
        found = set(MARK_RE.findall(text))
        for group in VERIFIES_RE.findall(text):
            found.update(ANY_ID_RE.findall(group))
        for rid in found:
            links.setdefault(rid, []).append(str(py.relative_to(root)))
    return links


def check(root: Path, req_dirs: tuple[str, ...] = ("aspice", "stages"), test_dir: str = "tests") -> Report:
    reqs, errors = collect_requirements(root, req_dirs)
    gaps: list[str] = []
    links = collect_test_links(root, test_dir)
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
        lines.append(f"| {r.rid} | {r.title} | {', '.join(r.parents) or '—'} | {tests} | {r.source} |")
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
        out = args.root / args.write
        out.write_text(render_matrix(report), encoding="utf-8")
        print(f"wrote {out.relative_to(args.root)}")
    failed = bool(report.errors) or (args.strict and bool(report.gaps))
    print("result: FAIL" if failed else "result: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
