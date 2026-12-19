"""Explicit interruption recovery; preserve every checkpoint, including failed runs."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

from adlab.triage.agent import run_agent
from adlab.triage.baseline import predict
from adlab.triage.metrics import evaluate
from adlab.triage.ollama_local import OllamaLocal, query_windows
from adlab.triage.run_local import local_metadata, prepare, protocol_snapshot, verify_protocol
from adlab.triage.run_rules import digest


def schedule(ids):
    return [(eid, method) for i, eid in enumerate(ids)
            for method in ('rules', *(('tools', 'summary_only') if i % 2 == 0
                                     else ('summary_only', 'tools')))]


def read_prefix(path, expected):
    raw = path.read_bytes()
    if raw and not raw.endswith(b'\n'):
        raise ValueError('Incomplete checkpoint line; preserve and inspect manually')
    rows = [json.loads(line) for line in raw.splitlines()]
    keys = [(r['episode_id'], r['method']) for r in rows]
    if keys != expected[:len(keys)] or len(keys) > len(expected):
        raise ValueError('Checkpoint is not an exact scheduled prefix')
    return raw, rows


def continue_runs(data, expected, rows, output, model_factory):
    """Append missing suffix only; error rows are completed checkpoints too."""
    with (output / 'runs.jsonl').open('ab') as handle:
        for eid, method in expected[len(rows):]:
            obs = data[eid]
            if method == 'rules':
                start = perf_counter()
                try:
                    prediction = predict(obs)
                    status, error = ('ok' if prediction else 'abstention'), None
                except (ValueError, KeyError, TypeError, OverflowError) as exc:
                    prediction, status, error = None, 'error', type(exc).__name__
                row = {'episode_id': eid, 'method': method, 'status': status,
                       'prediction': prediction, 'error': error,
                       'latency_s': perf_counter() - start, 'cost_usd': 0.0,
                       'input_tokens': 0, 'output_tokens': 0}
            else:
                row = run_agent(obs, model_factory(query_windows(obs)), mode=method, max_window_s=1)
            handle.write((json.dumps(row, allow_nan=False) + '\n').encode())
            handle.flush()
            rows.append(row)
            print(f'{len(rows)}/{len(expected)} {eid} {method}: {row["status"]}', flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'output', 'observations', 'split', 'references', 'protocol-lock'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Use a new recovery directory')
    meta = json.loads((args.source / 'metadata.json').read_text())
    if meta['subset'] != 'evaluation' or meta.get('completed_at'):
        raise ValueError('Expected unfinished evaluation')
    runtime = local_metadata()
    snapshot = protocol_snapshot(args.split, args.references, runtime)
    lock_hash = verify_protocol(args.protocol_lock, snapshot)
    for key in ('code_sha256', 'reference_sha256', 'split_sha256'):
        if meta[key] != snapshot[key]:
            raise ValueError('Original metadata mismatch: ' + key)
    if meta['protocol_lock_sha256'] != lock_hash:
        raise ValueError('Original protocol lock mismatch')
    if (meta['installed_model']['digest'] != runtime['installed_model']['digest']
            or meta['ollama_version'] != runtime['ollama_version']):
        raise ValueError('Original model/runtime mismatch')
    _, data, hashes = prepare(args.observations, args.split, args.references, 'evaluation')
    if hashes != meta['observation_sha256']:
        raise ValueError('Observation hashes changed')
    expected = schedule(data)
    raw, rows = read_prefix(args.source / 'runs.jsonl', expected)
    if len(rows) == len(expected):
        raise ValueError('All predictions exist; only offline scoring is needed')
    source_hash = digest(args.source / 'runs.jsonl')
    args.output.mkdir(parents=True)
    (args.output / 'runs.jsonl').write_bytes(raw)
    meta['recovery'] = {
        'started_at': datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
        'source': str(args.source), 'source_runs_sha256': source_hash,
        'preserved_rows': len(rows), 'new_rows_planned': len(expected) - len(rows),
        'script_sha256': digest(Path(__file__)), 'argv': sys.argv,
        'reason': 'Execution environment disconnected; user confirmed original process exited.',
        'uncheckpointed_attempt': 'Next run may have started before disconnection; outcome and usage unknown.',
        'timing_limitation': 'Resumed session with a second neutral warmup; interrupted work is not timed.',
    }
    (args.output / 'metadata.json').write_text(json.dumps(meta, indent=2) + '\n')
    warmup = OllamaLocal().complete([{'role': 'user', 'content':
                                    'Return collision, uncertain, and evidence [0,0] as JSON.'}],
                                   tools=[], max_output_tokens=1024)
    (args.output / 'recovery-warmup.json').write_text(json.dumps({
        'input_tokens': warmup.input_tokens, 'output_tokens': warmup.output_tokens,
        'cost_usd': warmup.cost_usd, 'excluded_from_metrics': True}) + '\n')
    rows = continue_runs(data, expected, rows, args.output, lambda w: OllamaLocal(windows=w))
    if digest(args.source / 'runs.jsonl') != source_hash:
        raise ValueError('Source checkpoint changed during recovery')
    if digest(args.references) != meta['reference_sha256']:
        raise ValueError('References changed during recovery')
    refs = [json.loads(l) for l in args.references.read_text().splitlines() if l.strip()]
    ref_map = {r['episode_id']: r for r in refs}
    if len(ref_map) != len(refs):
        raise ValueError('Duplicate references')
    selected = [ref_map[eid] for eid in data]
    durations = {eid: obs['states'][-1]['time_s'] for eid, obs in data.items()}
    results = {m: evaluate(selected, [r for r in rows if r['method'] == m], durations)
               for m in ('rules', 'tools', 'summary_only')}
    (args.output / 'results.json').write_text(json.dumps(results, indent=2, allow_nan=False) + '\n')
    meta['completed_at'] = datetime.now(ZoneInfo('Asia/Seoul')).isoformat()
    (args.output / 'metadata.json').write_text(json.dumps(meta, indent=2) + '\n')
    print('Recovered evaluation complete; original files preserved.', flush=True)


if __name__ == '__main__':
    main()
