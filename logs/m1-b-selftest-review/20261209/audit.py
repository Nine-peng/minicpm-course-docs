"""Audit existing CUDA records and unchanged recorder code; does not load a model."""
import ast
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[2]
CORE = DOCS.parent / 'MiniCPM'
OLD = 'fac81a0834cce73d6cb91674772ee87e8fa2c7b4'
NEW = '1a9fd3e8a0722fe99996ca3e0ca66f4e4a88f7b2'


def code(sha):
    return subprocess.check_output(['git', '-C', str(CORE), 'show',
        f'{sha}:course/src/inference.py']).decode('utf-8')


def nodes(source):
    return {n.name: ast.dump(n, include_attributes=False)
            for n in ast.parse(source).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def stats(values):
    return dict(n=len(values), minimum=min(values), median=statistics.median(values),
                mean=statistics.mean(values), maximum=max(values), total=sum(values))


before, after = nodes(code(OLD)), nodes(code(NEW))
names = ('_StopRecorder', '_LogitsFallbackRecorder', '_encode', '_eos_ids')
unchanged = {name: before[name] == after[name] for name in names}
assert all(unchanged.values()), unchanged
report = dict(reviewed_b_commit=NEW, previous_b_commit=OLD,
              unchanged_components=unchanged, new_gpu_execution=False,
              evidence_scope='Prior batch=1 CUDA execution at 9fd1b77; not a GPU run of 1a9fd3e. Batch=2 early EOS is CPU fake-model evidence.',
              runs={})
for purpose in ('performance', 'quality'):
    path = DOCS / 'data/raw/m1-e00/20261209' / purpose / 'records.jsonl'
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    requests = [r for r in rows if r.get('kind') == 'request']
    mismatches = []
    checks = 0
    for r in requests:
        diagnostic = r['b_token_diagnostics']
        if (r['event_source'] != 'cuda_event' or
            len(diagnostic['token_events']) != r['generated_tokens']):
            mismatches.append([r['purpose'], r['repeat'], r['request_id'], 'row'])
        for batch in r['b_batch_checks']:
            checks += 1
            if (batch['event_steps'] != batch['generated_steps'] or
                batch['event_source'] != 'cuda_event' or
                batch['request_ids'] != [r['request_id']]):
                mismatches.append([r['purpose'], r['repeat'], r['request_id'], 'batch'])
    assert checks == len(requests), 'Expected batch=1 records'
    assert not mismatches, mismatches
    report['runs'][purpose] = dict(run_id=rows[0]['run_id'],
        execution_commit=rows[0]['config']['code_commit'],
        records_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        request_count=len(requests), batch_checks=checks, mismatches=mismatches,
        event_steps_total=sum(b['event_steps'] for r in requests for b in r['b_batch_checks']),
        generated_steps_total=sum(b['generated_steps'] for r in requests for b in r['b_batch_checks']),
        sync_total_ms=stats([r['sync_total_ms'] for r in requests]),
        sync_total_ms_measured=stats([r['sync_total_ms'] for r in requests if r['purpose'] != 'warmup']),
        first_event_ms=stats([r['b_token_diagnostics']['token_events'][0]['time_ms'] for r in requests]))
(HERE / 'audit.json').write_bytes((json.dumps(report, indent=2)+'\n').encode('utf-8'))
print(json.dumps(report, indent=2))
