"""Render a saved comparison without rerunning inference."""

import argparse
import json
from pathlib import Path


def number(value):
    return 'unknown' if value is None else f'{value:.4f}'


def render(source, output):
    if output.exists():
        raise ValueError('Use a new report directory')
    results = json.loads((source / 'results.json').read_text())
    metadata = json.loads((source / 'metadata.json').read_text())
    runs = [json.loads(line) for line in (source / 'runs.jsonl').read_text().splitlines()]
    slim = [{k: v for k, v in r.items() if k not in ('model_trace', 'tool_trace')} |
            {'tool_calls': [{'call': t['call'], 'status': t['status']}
                            for t in r.get('tool_trace', [])]} for r in runs]
    subset = metadata['subset']
    if subset not in ('development', 'evaluation'):
        raise ValueError('Unknown subset')
    text = [f'# A3 {subset} comparison', '',
            f"Model: `{metadata['model']}`; Ollama `{metadata['ollama_version']}`.",
            f"Run: {metadata['started_at']} to {metadata['completed_at']}.",
            f"Model digest: `{metadata['installed_model']['digest']}`.", '',
            f'**{subset.capitalize()} results against provisional AI-assisted references; not independent unseen gold.**',
            'All selected failure references are collision. Fixed-taxonomy macro-F1 averages',
            'over four failure types (absent classes score zero), so perfect collision',
            'classification alone yields 0.25. Cause macro-F1 averages over six types.',
            'Supported-class macro-F1 is secondary and reported separately.', '',
            '| Method | Valid / expected | Failure macro-F1 (4) | Cause macro-F1 (6) | Evidence hits | Mean latency (s) | API USD/run |',
            '|---|---:|---:|---:|---:|---:|---:|']
    for method, r in results.items():
        n = r['runs_expected']
        text.append(f"| {method} | {n-len(r['invalid_or_missing_ids'])}/{n} | "
                    f"{number(r['failure_type']['macro_f1'])} | {number(r['likely_cause']['macro_f1'])} | "
                    f"{r['evidence']['hits']}/{r['evidence']['denominator']} | "
                    f"{number(r['accounting']['latency_s']['mean_known'])} | "
                    f"{number(r['accounting']['cost_usd']['mean_known'])} |")
    text += ['', 'Evidence hit: interval IoU >= 0.5; failures remain misses. Missing reference',
             'fields are excluded per metric with explicit IDs in results.json. The A2 evidence',
             'windows remain provisional; disagreement does not establish which judgment is right.',
             'API fees exclude electricity/hardware. Unknown costs are not treated as zero.', '',
             '## Per-method confusion matrices', '',
             'Rows are reference labels, columns are predictions. Invalid/abstention is a column.']
    for method, r in results.items():
        text += ['', f'### {method}', '',
                 f"Invalid IDs: {r['invalid_or_missing_ids']}",
                 f"Excluded reference IDs: {r['excluded_reference_ids']}", '']
        for field in ('failure_type', 'likely_cause'):
            metric = r[field]
            matches = sum(row[i] for i, row in enumerate(metric['confusion_matrix']))
            text += [(f"{field}; matches: {matches}/{metric['valid_references']}; "
                     f"supported-class macro-F1: {number(metric['supported_class_macro_f1'])}"), '',
                     '| Reference | ' + ' | '.join(metric['column_labels']) + ' |',
                     '|---|' + '---:|' * len(metric['column_labels'])]
            for label, row in zip(metric['row_labels'], metric['confusion_matrix'], strict=True):
                text.append('| ' + label + ' | ' + ' | '.join(map(str, row)) + ' |')
            text.append('')
    text += ['## Per-run inspection', '',
             '| Episode | Method | Status | Reference cause | Predicted cause | Evidence | IoU | Seconds | API USD |',
             '|---|---|---|---|---|---|---:|---:|---:|']
    by_run = {(r['episode_id'], r['method']): r for r in runs}
    for method, r in results.items():
        for d in r['details']:
            run = by_run[d['episode_id'], method]
            prediction = d['prediction'] or {}
            text.append(f"| {d['episode_id']} | {method} | {d['run_status']} | {d['reference_cause']} | "
                        f"{prediction.get('likely_cause')} | {prediction.get('evidence')} | "
                        f"{number(d['evidence_iou'])} | {number(run['latency_s'])} | {number(run['cost_usd'])} |")
    text += ['', '## Protocol and limitations', '',
             '- Threshold rules see all sanitized states. Tools LLM sees the same summary as',
             '  the ablation plus one model-selected short state window; summary-only sees no states.',
             '- The required-tool workflow enforces both successful tools before final output.',
             '  The model chooses order/window ID; this is not spontaneous native function calling.',
             '- Fixed JSON schema constrains categories; validation checks evidence bounds.',
             '- One neutral warm-up precedes the batch. LLM order alternates by episode;',
             '  prompt caching and input size still affect latency. This is a single local run.',
             '- Failed runs are retained, with no whole-run retries. Partial results checkpoint per run.',
             f'- Only the {subset} subset was run. All reference cases were previously exposed;',
             '  references are AI-assisted and not independent gold truth.',
             '- Class coverage is inadequate to claim broad failure-type detection performance.',
             '- Review disagreements separately; preserve evaluated references and predictions.', '',
             '## Reproduce', '', 'From the repository root, with the project environment active:', '',
             '```bash',
             'PYTHONPATH=src python -m adlab.triage.run_local \\',
             '  --observations outputs/a3-observations-v1/episodes \\',
             '  --split annotations/triage-v0/a3-split.json \\',
             '  --references annotations/triage-v0/first-pass.jsonl \\',
             f'  --subset {subset} ' + (
                 '--protocol-lock reports/a3/evaluation-protocol-v1.json ' if subset == 'evaluation' else ''
             ) + '\\',
             f'  --output outputs/a3-{subset}-local-reproduction',
             'python tools/report_triage_comparison.py \\',
             f'  --source outputs/a3-{subset}-local-reproduction \\',
             f'  --output reports/a3/{subset}-local-reproduction', '```', '',
             'Use new directories. metadata.json records hashes, settings, warm-up policy and',
             'model/runtime identity. Reproducible commands do not guarantee bitwise-identical',
             'local inference across machines or runtime versions.']
    output.mkdir(parents=True)
    for name, content in [('results.json', results), ('metadata.json', metadata), ('runs.json', slim)]:
        (output / name).write_text(json.dumps(content, indent=2, allow_nan=False) + '\n')
    (output / 'README.md').write_text('\n'.join(text) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    render(args.source, args.output)
