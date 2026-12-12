import json
import runpy
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("MLR-002")
make_split = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/prepare_triage_split.py"))["make_split"]


def test_split_is_disjoint_stratified_and_order_independent(tmp_path):
    rows = [{"episode_id": str(i), "env_id": "highway-v0" if i < 10 else "merge-v1"} for i in range(20)]
    path = tmp_path / "labels.jsonl"
    path.write_text(''.join(json.dumps(row) + '\n' for row in rows))
    first = make_split(path)
    path.write_text(''.join(json.dumps(row) + '\n' for row in reversed(rows)))
    second = make_split(path)
    for subset in ("development_ids", "evaluation_ids"):
        assert first[subset] == second[subset]
        assert len(first[subset]) == 10
        assert sum(int(eid) < 10 for eid in first[subset]) == 5
    assert not set(first["development_ids"]) & set(first["evaluation_ids"])
    assert set(first["development_ids"] + first["evaluation_ids"]) == {str(i) for i in range(20)}


def test_duplicate_ids_rejected(tmp_path):
    path = tmp_path / "labels.jsonl"
    path.write_text('{"episode_id":"x","env_id":"merge-v1"}\n' * 20)
    with pytest.raises(ValueError, match="Duplicate"):
        make_split(path)
