import importlib.util
import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.req('MLR-002')
spec = importlib.util.spec_from_file_location(
    'recovery', Path(__file__).parents[1] / 'tools/resume_triage_evaluation.py')
recovery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recovery)


def test_prefix_rejects_duplicates_and_partial_lines(tmp_path):
    path = tmp_path / 'runs.jsonl'
    expected = recovery.schedule(['episode-000001'])
    row = {'episode_id': 'episode-000001', 'method': 'rules', 'status': 'error'}
    line = json.dumps(row).encode() + b'\n'
    path.write_bytes(line)
    assert recovery.read_prefix(path, expected)[1] == [row]
    path.write_bytes(line * 2)
    with pytest.raises(ValueError, match='prefix'):
        recovery.read_prefix(path, expected)
    path.write_bytes(line.rstrip())
    with pytest.raises(ValueError, match='Incomplete'):
        recovery.read_prefix(path, expected)


def test_recovery_skips_saved_errors_and_preserves_order(tmp_path, monkeypatch):
    expected = recovery.schedule(['a', 'b'])
    rows = [{'episode_id': e, 'method': m, 'status': 'error'} for e, m in expected[:2]]
    raw = ''.join(json.dumps(r) + '\n' for r in rows).encode()
    path = tmp_path / 'runs.jsonl'
    path.write_bytes(raw)
    calls = []

    def agent(obs, model, *, mode, max_window_s):
        calls.append((obs['id'], mode))
        return {'episode_id': obs['id'], 'method': mode, 'status': 'ok'}

    monkeypatch.setattr(recovery, 'run_agent', agent)
    monkeypatch.setattr(recovery, 'query_windows', lambda obs: {})
    monkeypatch.setattr(recovery, 'predict', lambda obs: None)
    recovery.continue_runs({'a': {'id': 'a'}, 'b': {'id': 'b'}}, expected,
                           rows, tmp_path, lambda windows: None)
    assert calls == [('a', 'summary_only'), ('b', 'summary_only'), ('b', 'tools')]
    assert path.read_bytes().startswith(raw)
    assert [(r['episode_id'], r['method']) for r in rows] == expected
