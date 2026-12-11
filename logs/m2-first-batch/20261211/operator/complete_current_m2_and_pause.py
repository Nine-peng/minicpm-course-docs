"""Finish bookkeeping for the current GPU child, then stop the suspended queue."""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT/'MiniCPM'
BASE = REPO/'course/results/m2-first-batch-20261211'
FOLDER = BASE/'e01-int8-performance'
DOCS = ROOT/'minicpm-course-docs/logs/m2-first-batch/20261211'
sys.path.insert(0, str(REPO))
from course.src.measurement.records import summarize


def dump_new(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


state = json.loads((BASE/'pause-request.json').read_bytes())
queue = psutil.Process(state['queue_pid'])
child = psutil.Process(state['child_pid'])
assert queue.create_time() == state['queue_created']
assert child.create_time() == state['child_created']
assert child.ppid() == queue.pid
assert queue.status() == psutil.STATUS_STOPPED
assert any(Path(a).name == 'run_m2_first_batch.py' for a in queue.cmdline())
assert 'course.scripts.run_experiment' in child.cmdline()
print('Waiting for existing INT8 child; subsequent GPU jobs are blocked.', flush=True)
while True:
    try:
        code = child.wait(timeout=15)
        break
    except psutil.TimeoutExpired:
        pass
print('Current experiment exit code:', code, flush=True)
dump_new(FOLDER/'exit-code.json', code)
bookkeeping_error = None
try:
    if code != 0:
        raise RuntimeError(f'Current experiment exited {code}; retain all original files')
    report = summarize(FOLDER/'records.jsonl')
    dump_new(FOLDER/'summary.json', report)
    ref = ROOT/'minicpm-course-docs/data/raw/m1-e00/20261209/performance/records.jsonl'
    with (FOLDER/'comparison.txt').open('xb') as stream:
        compared = subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.compare_m2',
                                  str(ref),str(FOLDER/'records.jsonl')],
                                  cwd=REPO,stdout=stream,stderr=subprocess.STDOUT)
    dump_new(FOLDER/'comparison-exit.json', compared.returncode)
    if compared.returncode:
        raise RuntimeError('Offline comparison failed; preserve outputs for review')
    print('INT8 complete and validated:', report['run_id'], flush=True)
except Exception as exc:
    bookkeeping_error = f'{type(exc).__name__}: {exc}'
    print(bookkeeping_error, flush=True)
finally:
    # Terminate only the suspended controller AFTER its GPU child has exited.
    # This is not recursive and never targets model processes.
    assert queue.create_time() == state['queue_created']
    assert queue.status() == psutil.STATUS_STOPPED
    queue.terminate()
    queue.wait(timeout=15)
    paused = dict(status='paused_by_user', pause_after='e01-int8-performance',
                  paused_utc=datetime.now(timezone.utc).isoformat(), current_run_exit=code,
                  bookkeeping_error=bookkeeping_error,
                  resume_requires_explicit_user_instruction=True,
                  remaining_jobs=['e01-int8-quality','e01-nf4-performance',
                                  'e01-nf4-quality','e02-fp16-cache-off'],
                  note='Controller was stopped intentionally after current GPU process exited; controller exit is not experiment failure.')
    dump_new(BASE/'pause-status.json', paused)
    dump_new(DOCS/'pause-status.json', paused)
print('PAUSED. No subsequent GPU experiment was launched.', flush=True)
sys.exit(1 if bookkeeping_error or code != 0 else 0)
