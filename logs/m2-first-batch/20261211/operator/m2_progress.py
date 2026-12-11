"""Read existing evidence only; never starts or resumes an experiment."""
import json
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root / 'MiniCPM/course/results/m2-first-batch-20261211'
print(datetime.now().isoformat(timespec='seconds'))
for folder in sorted(base.iterdir()):
    if not folder.is_dir():
        continue
    path = folder / 'records.jsonl'
    requests = []
    last = None
    batches = []
    if path.exists():
        with path.open(encoding='utf-8') as stream:
            for line in stream:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                last = row
                if row.get('kind') == 'request':
                    requests.append(row)
                if row.get('kind') == 'batch':
                    batches.append(row)
    cfg = json.loads((folder/'config.json').read_bytes())
    total = cfg['expected_samples'] * (cfg['warmup_runs'] + cfg['repeat_runs'])
    print(folder.name, f'{len(requests)}/{total}',
          'errors=' + str(sum(r['status'] != 'ok' for r in requests)),
          'last=' + str((last or {}).get('kind')),
          'purpose=' + str((last or {}).get('purpose')),
          'round=' + str((last or {}).get('repeat')))
    for name in ('exit-code.json', 'comparison-exit.json'):
        if (folder/name).exists():
            print(name, (folder/name).read_text().strip())

