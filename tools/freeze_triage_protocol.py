"""Freeze local A3 evaluation identity without loading episodes or calling the model."""

import argparse
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from adlab.triage.run_local import local_metadata, protocol_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split', required=True, type=Path)
    parser.add_argument('--references', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    snapshot = protocol_snapshot(args.split, args.references, local_metadata())
    payload = {'frozen_at': datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
               'snapshot': snapshot}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as handle:
        handle.write(json.dumps(payload, indent=2, allow_nan=False) + '\n')
    print(f'Protocol frozen: {args.output}; no inference performed.')


if __name__ == '__main__':
    main()
