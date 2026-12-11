"""Operator orchestration: frozen E01/E02 jobs, one run each, stop on failure."""
import ctypes
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / 'MiniCPM'
sys.path.insert(0, str(REPO))
from course.src.measurement.contract import read_config
from course.src.measurement.records import summarize


class Power(ctypes.Structure):
    _fields_ = [('ac', ctypes.c_ubyte), ('flag', ctypes.c_ubyte), ('battery', ctypes.c_ubyte),
                ('status', ctypes.c_ubyte), ('life', ctypes.c_ulong), ('full', ctypes.c_ulong)]


def environment():
    power = Power()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(power)) or power.ac != 1:
        raise RuntimeError('AC power unavailable; pause before starting experiment')
    gpu = []
    for _ in range(3):
        line = subprocess.check_output(['nvidia-smi', '--query-gpu=utilization.gpu,temperature.gpu,memory.used',
                                        '--format=csv,noheader,nounits'], text=True).strip()
        gpu.append(line)
        time.sleep(2)
    if any(float(line.split(',')[0]) > 10 for line in gpu):
        raise RuntimeError('GPU background load: ' + repr(gpu))
    return dict(utc=datetime.now(timezone.utc).isoformat(), ac=power.ac, gpu_samples=gpu,
                power_plan=subprocess.check_output(['powercfg', '/getactivescheme']).decode('utf-8', errors='replace'),
                python=sys.executable, packages={k: version(k) for k in
                    ('torch','transformers','accelerate','bitsandbytes','psutil')})


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


commit = subprocess.check_output(['git','rev-parse','HEAD'], cwd=REPO, text=True).strip()
assert commit == '861b625f42270c82cd1b99696a46f5b81782750b'
assert not subprocess.check_output(['git','status','--porcelain','--','course/src','course/scripts','course/configs'], cwd=REPO,text=True).strip()
base = REPO / 'course/results/m2-first-batch-20261211'
base.mkdir(exist_ok=False)
jobs = [(f'e01-{p}-{purpose}', f'm2-e01-{p}.{purpose}.json')
        for p in ('int8','nf4') for purpose in ('performance','quality')]
jobs.append(('e02-fp16-cache-off','m2-e02.performance.draft.json'))
for name, template_name in jobs:
    print('PREPARING', name, flush=True)
    env = environment()
    folder = base / name
    folder.mkdir()
    source = REPO / 'course/configs' / template_name
    cfg = json.loads(source.read_bytes())
    inputs = (source.parent / cfg['prompts_path']).read_bytes()
    assert hashlib.sha256(inputs).hexdigest() == cfg['prompts_sha256']
    cfg.update(status='frozen', pending_agreement=[], code_commit=commit,
               prompts_path='inputs.jsonl',
               environment_notes='A execution after user resumed formal work; AC connected; GPU <=10% across three pre-run samples; Windows Balanced plan; same .venv-m0; thread=1; RSS=10ms; see environment-before.json. Diagnostic event boundary unchanged; no formal TTFT claimed.')
    (folder/'inputs.jsonl').write_bytes(inputs)
    (folder/'template.source.json').write_bytes(source.read_bytes())
    dump(folder/'config.json', cfg)
    dump(folder/'environment-before.json', env)
    read_config(folder/'config.json')
    print('RUNNING', name, flush=True)
    with (folder/'console.log').open('wb') as console:
        result = subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.run_experiment',
            str(folder/'config.json'),'--output',str(folder/'records.jsonl')],cwd=REPO,stdout=console,stderr=subprocess.STDOUT)
    dump(folder/'exit-code.json', result.returncode)
    if result.returncode:
        raise RuntimeError(f'{name} failed; retain output and do not rerun automatically')
    report = summarize(folder/'records.jsonl')
    dump(folder/'summary.json', report)
    ref = (ROOT/'minicpm-course-docs/data/raw/m1-e00/20261209/performance/records.jsonl'
           if cfg['purpose']=='performance' else ROOT/'minicpm-course-docs/logs/m1-quality-v3-full/20261210/full520.jsonl')
    with (folder/'comparison.txt').open('wb') as console:
        comparison = subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.compare_m2',str(ref),str(folder/'records.jsonl')],cwd=REPO,stdout=console,stderr=subprocess.STDOUT)
    dump(folder/'comparison-exit.json',comparison.returncode)
    if comparison.returncode:
        raise RuntimeError(f'{name} comparison failed; stop to review')
    print('COMPLETED',name,'run_id='+report['run_id'],flush=True)
print('ALL_JOBS_COMPLETED',flush=True)
