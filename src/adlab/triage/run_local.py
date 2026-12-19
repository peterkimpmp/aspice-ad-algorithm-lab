"""Reproducible rules/local-LLM comparison with a locked evaluation protocol."""

import argparse
import json
import platform
import subprocess
import sys
from datetime import datetime
from http.client import HTTPConnection
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

from adlab.triage.agent import run_agent
from adlab.triage.baseline import CONFIG, predict
from adlab.triage.metrics import evaluate
from adlab.triage.observations import EpisodeTools
from adlab.triage.ollama_local import MODEL, OllamaLocal, query_windows
from adlab.triage.run_rules import digest


def local_metadata():
    conn = HTTPConnection('127.0.0.1', 11434, timeout=30)
    try:
        values = {}
        for name in ('version', 'tags'):
            conn.request('GET', '/api/' + name)
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError('Cannot record local model metadata')
            values[name] = json.loads(response.read())
        matches = [m for m in values['tags']['models'] if m['name'] == MODEL]
        if len(matches) != 1:
            raise ValueError('Expected exactly one installed model')
        return {'ollama_version': values['version']['version'], 'installed_model': matches[0]}
    finally:
        conn.close()


def prepare(observations, split_path, reference_path, subset="development"):
    if subset not in ("development", "evaluation"):
        raise ValueError("Unknown subset")
    split = json.loads(split_path.read_text())
    if digest(reference_path) != split['reference_sha256']:
        raise ValueError('Reference hash differs from frozen split')
    for name in ('development_ids', 'evaluation_ids'):
        if not split[name] or len(split[name]) != len(set(split[name])):
            raise ValueError('Empty or duplicate split IDs')
    ids = split[subset + '_ids']
    if set(split['development_ids']) & set(split['evaluation_ids']):
        raise ValueError('Overlapping split')
    data, hashes = {}, {}
    for eid in ids:
        if not (eid.startswith('episode-') and len(eid) == 14 and eid[8:].isdigit()):
            raise ValueError('Invalid episode ID')
        path = observations / f'{eid}.json'
        observation = json.loads(path.read_text())
        if observation['episode_id'] != eid:
            raise ValueError('Observation ID mismatch')
        EpisodeTools(observation)
        data[eid], hashes[eid] = observation, digest(path)
    return split, data, hashes


def run_comparison(data, output, model_factory):
    """Inference only: no reference argument, one attempt per method/episode."""
    runs = {method: [] for method in ('rules', 'tools', 'summary_only')}
    with (output / 'runs.jsonl').open('x') as handle:
        for index, (eid, observation) in enumerate(data.items()):
            start = perf_counter()
            try:
                prediction = predict(observation)
                status, error = ('ok' if prediction else 'abstention'), None
            except (ValueError, KeyError, TypeError, OverflowError) as exc:
                prediction, status, error = None, 'error', type(exc).__name__
            rule = {'episode_id': eid, 'method': 'rules', 'status': status,
                    'prediction': prediction, 'error': error,
                    'latency_s': perf_counter() - start, 'cost_usd': 0.0,
                    'input_tokens': 0, 'output_tokens': 0}
            order = ('tools', 'summary_only') if index % 2 == 0 else ('summary_only', 'tools')
            for method in ('rules', *order):
                run = rule if method == 'rules' else run_agent(
                    observation, model_factory(query_windows(observation)),
                    mode=method, max_window_s=1)
                runs[method].append(run)
                handle.write(json.dumps(run, allow_nan=False) + '\n')
                handle.flush()
                print(f'{eid} {method}: {run["status"]} ({run["latency_s"]:.2f}s)', flush=True)
    return runs


def protocol_snapshot(split_path, reference_path, runtime):
    """Fingerprint inputs/code without parsing reference labels or loading observations."""
    if digest(reference_path) != json.loads(split_path.read_text())['reference_sha256']:
        raise ValueError('Reference hash differs from frozen split')
    return {
        'version': 1, 'model': MODEL,
        'model_digest': runtime['installed_model']['digest'],
        'ollama_version': runtime['ollama_version'],
        'split_sha256': digest(split_path), 'reference_sha256': digest(reference_path),
        'code_sha256': {p.name: digest(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
        'rules_config': CONFIG,
        'scope': 'Provisional previously exposed references; not independent unseen gold',
    }


def verify_protocol(lock_path, current):
    if lock_path is None:
        raise ValueError('Evaluation requires --protocol-lock')
    saved = json.loads(lock_path.read_text())
    if saved['snapshot'] != current:
        raise ValueError('Frozen protocol differs from current code, model, split or references')
    return digest(lock_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observations', type=Path, required=True)
    parser.add_argument('--split', type=Path, required=True)
    parser.add_argument('--references', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--subset', choices=('development', 'evaluation'), default='development')
    parser.add_argument('--protocol-lock', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Use a new output directory; partial runs are never overwritten')
    if args.subset == 'evaluation' and args.protocol_lock is None:
        raise ValueError('Evaluation requires --protocol-lock')
    runtime = local_metadata()
    lock_hash = None
    if args.subset == 'evaluation' or args.protocol_lock is not None:
        lock_hash = verify_protocol(
            args.protocol_lock, protocol_snapshot(args.split, args.references, runtime))
    split, data, hashes = prepare(args.observations, args.split, args.references, args.subset)
    model = OllamaLocal()
    metadata = {
        'subset': args.subset, 'protocol_lock_sha256': lock_hash, 'model': MODEL, **runtime,
        'started_at': datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
        'reference_sha256': digest(args.references), 'split_sha256': digest(args.split),
        'observation_sha256': hashes,
        'code_sha256': {p.name: digest(p) for p in Path(__file__).parent.glob('*.py')},
        'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        'git_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], text=True).strip()),
        'python': platform.python_version(), 'platform': platform.platform(), 'argv': sys.argv,
        'protocol': 'schema-constrained window-menu workflow v2; required tools, one state window',
        'settings': {'think': False, 'temperature': 0, 'seed': 11, 'num_ctx': 32768,
                     'max_output_tokens': 1024, 'max_model_calls': 8, 'max_tool_calls': 6,
                     'max_repairs': 1, 'max_window_s': 1, 'max_input_bytes': 48000},
        'rules_config': CONFIG, 'reference_status': split['reference_status'],
        'prior_exposure': split['prior_exposure'],
        'warmup_policy': 'One neutral JSON request before batch, excluded from metrics; alternating LLM order',
        'latency_scope': 'run_agent including tools or predict; excludes file IO, setup and scoring',
        'cost_scope': 'local API fee only; hardware/electricity excluded; unknown totals retained',
    }
    args.output.mkdir(parents=True)
    (args.output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    warmup = model.complete([{'role': 'user', 'content':
                             'Return collision, uncertain, and evidence [0,0] as JSON.'}],
                            tools=[], max_output_tokens=1024)
    (args.output / 'warmup.json').write_text(json.dumps({
        'input_tokens': warmup.input_tokens, 'output_tokens': warmup.output_tokens,
        'cost_usd': warmup.cost_usd, 'excluded_from_metrics': True}) + '\n')
    runs = run_comparison(data, args.output, lambda windows: OllamaLocal(windows=windows))
    if digest(args.references) != metadata['reference_sha256']:
        raise ValueError('Reference changed during inference')
    # Reference contents enter only after all predictions have been checkpointed.
    refs = [json.loads(line) for line in args.references.read_text().splitlines() if line.strip()]
    ref_map = {r['episode_id']: r for r in refs}
    if len(ref_map) != len(refs):
        raise ValueError('Duplicate reference IDs')
    selected = [ref_map[eid] for eid in data]
    durations = {eid: obs['states'][-1]['time_s'] for eid, obs in data.items()}
    results = {method: evaluate(selected, rows, durations) for method, rows in runs.items()}
    (args.output / 'results.json').write_text(json.dumps(results, indent=2, allow_nan=False) + '\n')
    metadata['completed_at'] = datetime.now(ZoneInfo('Asia/Seoul')).isoformat()
    (args.output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(f'Completed {args.subset} comparison.', flush=True)


if __name__ == '__main__':
    main()
