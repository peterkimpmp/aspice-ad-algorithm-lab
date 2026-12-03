"""Tests for tools/trace_check.py (the repo's own traceability gate)."""
# trace-check: ignore-file  (fixtures below mention requirement IDs on purpose)
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("trace_check", ROOT / "tools" / "trace_check.py")
assert _spec is not None and _spec.loader is not None
trace_check = importlib.util.module_from_spec(_spec)
sys.modules["trace_check"] = trace_check  # dataclasses resolve their module via sys.modules
_spec.loader.exec_module(trace_check)


def _write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _chain(root: Path, with_test: bool = True) -> None:
    _write(root, "aspice/01-stakeholder.md", "## STK-001 — Stay in lane\nText.\n")
    _write(root, "aspice/02-system.md", "## SYS-001 — Lane keeping\nDerived from: STK-001\n")
    _write(root, "aspice/03-software.md", "### SWR-001 — Pure pursuit\nDerived from: SYS-001\n")
    if with_test:
        _write(root, "tests/test_pp.py", '@pytest.mark.req("SWR-001")\ndef test_x():\n    pass\n')


def test_complete_chain_passes_strict(tmp_path):
    _chain(tmp_path)
    report = trace_check.check(tmp_path)
    assert set(report.reqs) == {"STK-001", "SYS-001", "SWR-001"}
    assert report.errors == [] and report.gaps == []
    assert report.reqs["SWR-001"].tests == ["tests/test_pp.py"]


def test_untested_software_requirement_is_a_gap(tmp_path):
    _chain(tmp_path, with_test=False)
    report = trace_check.check(tmp_path)
    assert any(g.startswith("T3 SWR-001") for g in report.gaps)
    assert trace_check.main(["--root", str(tmp_path)]) == 0
    assert trace_check.main(["--root", str(tmp_path), "--strict"]) == 1


def test_missing_parent_is_a_gap(tmp_path):
    _write(tmp_path, "aspice/03-software.md", "### SWR-002 — Orphan\nNo parent here.\n")
    report = trace_check.check(tmp_path)
    assert any(g.startswith("T2 SWR-002") for g in report.gaps)


def test_dangling_links_are_errors(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "tests/test_bad.py", "# Verifies: SWR-999\n")
    _write(tmp_path, "aspice/04-more.md", "### SWR-003 — Bad parent\nDerived from: SYS-404\n")
    report = trace_check.check(tmp_path)
    assert any("T4 dangling test link SWR-999" in e for e in report.errors)
    assert any("T4 dangling parent SYS-404" in e for e in report.errors)
    assert trace_check.main(["--root", str(tmp_path)]) == 1


def test_duplicate_declaration_is_an_error(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "stages/S1/requirements.md", "### SWR-001 — Again\nDerived from: SYS-001\n")
    report = trace_check.check(tmp_path)
    assert any(e.startswith("T1 duplicate SWR-001") for e in report.errors)


def test_fenced_blocks_and_comments_do_not_declare(tmp_path):
    _write(
        tmp_path,
        "aspice/template.md",
        "```markdown\n### SWR-001 — example only\n```\n<!--\n### SWR-002 — hidden\n-->\n",
    )
    report = trace_check.check(tmp_path)
    assert report.reqs == {}


def test_verifies_line_accepts_several_ids(tmp_path):
    _chain(tmp_path, with_test=False)
    _write(tmp_path, "aspice/03b.md", "### MLR-001 — Detector recall\nDerived from: SYS-001\n")
    _write(tmp_path, "tests/test_multi.py", '"""Verifies: SWR-001, MLR-001"""\n')
    report = trace_check.check(tmp_path)
    assert report.gaps == []


def test_write_matrix(tmp_path):
    _chain(tmp_path)
    assert trace_check.main(["--root", str(tmp_path), "--strict", "--write", "aspice/trace-matrix.md"]) == 0
    text = (tmp_path / "aspice" / "trace-matrix.md").read_text(encoding="utf-8")
    assert "| SWR-001 | Pure pursuit | SYS-001 | tests/test_pp.py |" in text


def test_ignore_marker_skips_fixture_files(tmp_path):
    _chain(tmp_path, with_test=False)
    _write(tmp_path, "tests/test_fixture.py", "# trace-check: ignore-file\n# Verifies: SWR-001, SWR-777\n")
    report = trace_check.check(tmp_path)
    assert report.errors == []
    assert any(g.startswith("T3 SWR-001") for g in report.gaps)


def test_safety_chain_goal_to_scenario(tmp_path):
    _write(tmp_path, "aspice/safety/hara.md", "## SG-001 — Avoid unintended lane departure\n")
    _write(tmp_path, "aspice/02-system.md", "## SYS-001 — Lane keeping\nDerived from: SG-001\n")
    _write(tmp_path, "aspice/safety/sotif.md", "## TC-001 — Faded lane markings\nDerived from: SG-001\n")
    _write(tmp_path, "aspice/safety/scenarios.md", "## SCN-001 — Curve with faded markings at 80 km/h\nDerived from: TC-001\n")
    report = trace_check.check(tmp_path)
    assert report.errors == []
    assert [g.split()[1] for g in report.gaps] == ["SCN-001"]  # scenario still needs a test
    _write(tmp_path, "tests/test_scn.py", "# Verifies: SCN-001\n")
    assert trace_check.check(tmp_path).gaps == []


def test_wrong_parent_type_is_a_gap(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "aspice/05-scn.md", "## SCN-002 — Cut-in\nDerived from: STK-001\n")
    report = trace_check.check(tmp_path)
    assert any(g.startswith("T2 SCN-002") for g in report.gaps)


# --- regressions from the independent review (2026-12-03) -----------------

def test_r1_fence_closes_only_on_same_char_and_length(tmp_path):
    _write(tmp_path, "aspice/a.md",
           "````markdown\n```markdown\n### SWR-009 — ex\nDerived from: SYS-999\n```\n````\n"
           "```text\n~~~\n### SWR-010 — ex\n```\n")
    report = trace_check.check(tmp_path)
    assert report.reqs == {} and report.errors == []


def test_r2_comment_markers_inside_inline_code_do_not_hide_items(tmp_path):
    _write(tmp_path, "aspice/a.md",
           "Start drafts with `<!--`.\n### SWR-002 — Untested orphan\nClose with `-->`.\n")
    report = trace_check.check(tmp_path)
    assert "SWR-002" in report.reqs


def test_r3_heading_variants_are_declared(tmp_path):
    _write(tmp_path, "aspice/a.md",
           "﻿### `SWR-002` — code id\n\n### **SWR-003** — bold id\n\n   ### SWR-004 — indented\n")
    assert set(trace_check.check(tmp_path).reqs) == {"SWR-002", "SWR-003", "SWR-004"}


def test_r4_commented_out_marker_does_not_verify(tmp_path):
    _chain(tmp_path, with_test=False)
    _write(tmp_path, "tests/test_off.py", '# @pytest.mark.req("SWR-001")\n# def test_disabled(): ...\n')
    assert any(g.startswith("T3 SWR-001") for g in trace_check.check(tmp_path).gaps)


def test_r5_ids_with_more_digits_are_not_truncated(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "aspice/b.md", "### SWR-1000 — long id\nDerived from: SYS-001\n")
    _write(tmp_path, "tests/test_long.py", "# Verifies: SWR-1000\n")
    report = trace_check.check(tmp_path)
    assert "SWR-1000" in report.reqs and report.reqs["SWR-1000"].tests
    assert report.reqs["SWR-001"].tests == ["tests/test_pp.py"]


def test_r6_indented_code_does_not_add_parents(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "aspice/03-software.md",
           "### SWR-001 — Pure pursuit\nDerived from: SYS-001\n\nExample:\n\n    Derived from: SYS-404\n")
    assert trace_check.check(tmp_path).errors == []


def test_r7_deeper_subheading_and_list_item_keep_the_item(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "aspice/c.md",
           "### SWR-002 — With rationale\n#### Rationale\nBecause.\n- Derived from: SYS-001\n")
    report = trace_check.check(tmp_path)
    assert report.reqs["SWR-002"].parents == ["SYS-001"]


def test_r8_ignore_marker_must_be_its_own_comment_line(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "tests/test_msg.py", 'MSG = "# trace-check: ignore-file"\n# Verifies: SWR-999\n')
    assert any("SWR-999" in e for e in trace_check.check(tmp_path).errors)


def test_r9_marker_with_several_ids_and_trailing_comma(tmp_path):
    _chain(tmp_path, with_test=False)
    _write(tmp_path, "aspice/d.md", "### MLR-001 — Recall\nDerived from: SYS-001\n")
    _write(tmp_path, "tests/test_m.py",
           'import pytest\n\n@pytest.mark.req(\n    "SWR-001",\n    "MLR-001",\n)\ndef test_x():\n    pass\n')
    assert trace_check.check(tmp_path).gaps == []


def test_r10_bad_encoding_and_write_paths_do_not_crash(tmp_path):
    _chain(tmp_path)
    (tmp_path / "aspice" / "cp949.md").write_bytes("### 요구사항\n".encode("cp949"))
    report = trace_check.check(tmp_path)
    assert any("not UTF-8" in e for e in report.errors)
    (tmp_path / "aspice" / "cp949.md").unlink()
    out = tmp_path / "elsewhere" / "m.md"
    assert trace_check.main(["--root", str(tmp_path), "--write", str(out)]) == 0 and out.exists()
    assert trace_check.main(["--root", str(tmp_path), "--write", "aspice/sub/m.md"]) == 0


def test_r11_matrix_escapes_pipes_and_closing_hashes(tmp_path):
    _chain(tmp_path)
    _write(tmp_path, "aspice/e.md", "### SWR-005 — Speed | heading ##\nDerived from: SYS-001\n")
    text = trace_check.render_matrix(trace_check.check(tmp_path))
    assert "| SWR-005 | Speed \\| heading | SYS-001 |" in text
