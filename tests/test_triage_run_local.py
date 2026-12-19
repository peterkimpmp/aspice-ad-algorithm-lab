import json

import pytest
from test_triage_observations import records

from adlab.triage.agent import Reply
from adlab.triage.observations import export_observations
from adlab.triage.run_local import prepare, run_comparison
from adlab.triage.run_rules import digest

pytestmark = pytest.mark.req('MLR-002')


def test_failed_tool_runs_checkpointed_and_order_alternates(tmp_path):
    observations = {}
    for eid in ('episode-000001', 'episode-000002'):
        raw = records()
        for row in raw:
            row['episode_id'] = eid
        observations[eid] = export_observations(raw)

    class SummaryModel:
        def complete(self, *args, **kwargs):
            # Valid summary prediction; invalid tools run because no tools called.
            return Reply(text='{"failure_type":"collision","likely_cause":"uncertain",'
                              '"evidence":[0,1]}', cost_usd=0.0)

    runs = run_comparison(observations, tmp_path, lambda _: SummaryModel())
    saved = [json.loads(line) for line in (tmp_path / 'runs.jsonl').read_text().splitlines()]
    assert len(saved) == 6
    assert [r['method'] for r in saved] == [
        'rules', 'tools', 'summary_only', 'rules', 'summary_only', 'tools']
    assert all(r['status'] == 'error' for r in runs['tools'])
    assert all(r['status'] == 'ok' for r in runs['summary_only'])
    with pytest.raises(FileExistsError):
        run_comparison(observations, tmp_path, lambda _: SummaryModel())


def test_prepare_never_opens_evaluation_observations(tmp_path):
    obs = export_observations(records())
    (tmp_path / 'episode-000001.json').write_text(json.dumps(obs))
    refs = tmp_path / 'refs.jsonl'
    refs.write_text('not parsed during inference preparation')
    split = tmp_path / 'split.json'
    content = {'reference_sha256': digest(refs), 'development_ids': ['episode-000001'],
               'evaluation_ids': ['episode-000999']}
    split.write_text(json.dumps(content))
    _, data, hashes = prepare(tmp_path, split, refs)
    assert list(data) == list(hashes) == ['episode-000001']
    content['evaluation_ids'] = ['episode-000001']
    split.write_text(json.dumps(content))
    with pytest.raises(ValueError, match='Overlapping'):
        prepare(tmp_path, split, refs)


def test_evaluation_preparation_only_loads_selected_ids(tmp_path):
    obs = export_observations(records())
    (tmp_path / 'episode-000001.json').write_text(json.dumps(obs))
    refs = tmp_path / 'refs.jsonl'
    refs.write_text('reference content must not be parsed here')
    split = tmp_path / 'split.json'
    content = {'reference_sha256': digest(refs), 'development_ids': ['episode-000999'],
               'evaluation_ids': ['episode-000001']}
    split.write_text(json.dumps(content))
    _, data, _ = prepare(tmp_path, split, refs, 'evaluation')
    assert list(data) == ['episode-000001']
    content['evaluation_ids'] *= 2
    split.write_text(json.dumps(content))
    with pytest.raises(ValueError, match='duplicate'):
        prepare(tmp_path, split, refs, 'evaluation')


def test_lock_rejects_changed_model_code_references_and_split(tmp_path):
    from copy import deepcopy

    from adlab.triage.run_local import protocol_snapshot, verify_protocol

    refs = tmp_path / 'refs.jsonl'
    refs.write_text('not parsed')
    split = tmp_path / 'split.json'
    split.write_text(json.dumps({'reference_sha256': digest(refs)}))
    runtime = {'installed_model': {'digest': 'original'}, 'ollama_version': 'local'}
    snapshot = protocol_snapshot(split, refs, runtime)
    lock = tmp_path / 'lock.json'
    lock.write_text(json.dumps({'snapshot': snapshot}))
    assert verify_protocol(lock, snapshot) == digest(lock)
    with pytest.raises(ValueError, match='requires'):
        verify_protocol(None, snapshot)
    for field in ('model_digest', 'ollama_version', 'code_sha256',
                  'reference_sha256', 'split_sha256'):
        changed = deepcopy(snapshot)
        changed[field] = 'changed'
        with pytest.raises(ValueError, match='differs'):
            verify_protocol(lock, changed)


def test_evaluation_cli_requires_lock_before_runtime_or_observations(monkeypatch, tmp_path):
    from adlab.triage import run_local

    def forbidden():
        pytest.fail('Runtime must not be contacted before rejecting missing lock')

    monkeypatch.setattr(run_local, 'local_metadata', forbidden)
    monkeypatch.setattr('sys.argv', ['run_local', '--subset', 'evaluation',
                       '--observations', str(tmp_path), '--split', 'missing-split',
                       '--references', 'missing-refs', '--output', str(tmp_path / 'new')])
    with pytest.raises(ValueError, match='requires'):
        run_local.main()
