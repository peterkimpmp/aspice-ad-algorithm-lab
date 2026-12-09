"""Check missing values, degenerate categories, and invalid episode joins."""

import runpy
from pathlib import Path

import pytest

MODULE = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/calculate_agreement.py"))


def test_uncertain_is_category_and_missing_is_excluded():
    first = {"a": {"x": "collision"}, "b": {"x": "collision"}, "c": {"x": "uncertain"}}
    review = {"c": {"x": "uncertain"}, "b": {"x": None}, "a": {"x": "uncertain"}}
    result = MODULE["agreement"](first, review, "x", "x")
    assert result["valid_pairs"] == 2
    assert result["excluded_ids"] == ["b"]
    assert result["observed_agreement"] == 0.5
    assert result["kappa"] == 0


@pytest.mark.parametrize("value,reason", [
    ("collision", "expected_agreement_equals_one"), (None, "no_valid_pairs")
])
def test_undefined_kappa(value, reason):
    rows = {"a": {"x": value}}
    result = MODULE["agreement"](rows, rows, "x", "x")
    assert result["kappa"] is None
    assert result["kappa_undefined_reason"] == reason


def test_duplicate_ids_rejected(tmp_path):
    path = tmp_path / "labels.jsonl"
    path.write_text('{"episode_id":"a"}\n' * 2)
    with pytest.raises(ValueError, match="Duplicate"):
        MODULE["read_records"](path)


def test_unknown_review_id_rejected(tmp_path):
    (tmp_path / "ai-assisted").mkdir()
    (tmp_path / "first-pass.jsonl").write_text('{"episode_id":"a"}\n')
    (tmp_path / "ai-assisted/ai-assisted-review.jsonl").write_text('{"episode_id":"b"}\n')
    with pytest.raises(ValueError, match="missing from first pass"):
        MODULE["calculate"](tmp_path)
