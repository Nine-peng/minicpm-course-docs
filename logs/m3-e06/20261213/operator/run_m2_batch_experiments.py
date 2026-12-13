"""Execute E04 then E05 once, with frozen snapshots and incremental archives."""
import ctypes
import hashlib
import json
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'MiniCPM'
BASE=REPO/'course/results/m2-batch-experiments-20261211'
ARCHIVE=ROOT/'minicpm-course-docs/logs/m2-batch-experiments/20261211'
COMMIT='9c832a0412c2271a5b7bded02180be7409e3ef3d'
sys.path.insert(0,str(REPO))
from course.src.measurement.contract import read_config
from course.src.measurement.records import summarize


def save(path,data,exclusive=True):
    with path.open('x' if exclusive else 'w',encoding='utf-8',newline='\n') as stream:
        json.dump(data,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def environment():
    class Power(ctypes.Structure):
        _fields_=[('ac',ctypes.c_ubyte),('flag',ctypes.c_ubyte),('battery',ctypes.c_ubyte),
                  ('status',ctypes.c_ubyte),('life',ctypes.c_ulong),('full',ctypes.c_ulong)]
    power=Power()
    assert ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(power)) and power.ac==1,'AC required'
    gpu=[]
    for _ in range(3):
        gpu.append(subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,temperature.gpu,memory.used',
                                           '--format=csv,noheader,nounits'],text=True).strip())
        time.sleep(2)
    assert all(float(x.split(',')[0])<=10 for x in gpu),'GPU background load: '+repr(gpu)
    return dict(utc=datetime.now(timezone.utc).isoformat(),ac=power.ac,gpu_samples=gpu,python=sys.executable,
                power_plan=subprocess.check_output(['powercfg','/getactivescheme']).decode('utf-8',errors='replace'),
                packages={k:version(k) for k in ('torch','transformers','accelerate','bitsandbytes','psutil')})


def state(status,**extra):
    data=dict(status=status,updated_utc=datetime.now(timezone.utc).isoformat(),code_commit=COMMIT,**extra)
    save(BASE/'queue-status.json',data,False)
    save(ARCHIVE/'queue-status.json',data,False)


def archive(folder):
    target=ARCHIVE/folder.name
    target.mkdir(exist_ok=False)
    for file in folder.iterdir():
        if file.is_file():
            shutil.copyfile(file,target/file.name)
            assert file.read_bytes()==(target/file.name).read_bytes()
    save(target/'SHA256.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in sorted(target.iterdir()) if p.is_file()})


def run():
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==COMMIT
    assert not subprocess.check_output(['git','status','--porcelain','--','course/src','course/scripts','course/configs'],
                                       cwd=REPO,text=True).strip()
    smoke=REPO/'course/results/m2-batch-validation-20261211/records.jsonl'
    last=json.loads(smoke.read_text(encoding='utf-8').splitlines()[-1])
    assert last['code_commit']==COMMIT and last['passed'] and last['all_outputs_equal']
    BASE.mkdir(exist_ok=False)
    ARCHIVE.mkdir(parents=True,exist_ok=True)
    save(BASE/'execution-plan.json',dict(code_commit=COMMIT,smoke_sha256=hashlib.sha256(smoke.read_bytes()).hexdigest(),
         jobs=['e04-fp16-batch2-original','e05-fp16-batch2-length'],
         stop_control='Create pause-after-current.flag to stop before the next GPU experiment',
         no_repeats='Reuse M1 E00 for E04 and this E04 for E05; no batch4 or extra quality experiment'))
    shutil.copyfile(BASE/'execution-plan.json',ARCHIVE/'execution-plan.json')
    completed=[]
    try:
        for exp,name in [('e04','e04-fp16-batch2-original'),('e05','e05-fp16-batch2-length')]:
            if (BASE/'pause-after-current.flag').exists():
                state('paused_by_user',completed=completed,next_job=name)
                return
            state('preparing',completed=completed,current_job=name)
            env=environment()
            source=REPO/f'course/configs/m2-{exp}.performance.draft.json'
            cfg=json.loads(source.read_bytes())
            inputs=(source.parent/cfg['prompts_path']).read_bytes()
            assert hashlib.sha256(inputs).hexdigest()==cfg['prompts_sha256']
            if exp=='e04':
                reference=ROOT/'minicpm-course-docs/data/raw/m1-e00/20261209/performance/records.jsonl'
            else:
                reference=BASE/'e04-fp16-batch2-original/records.jsonl'
                with reference.open(encoding='utf-8') as stream:
                    header=json.loads(next(stream))
                cfg.update(baseline_run_id=header['run_id'],baseline_code_commit=header['config']['code_commit'],
                           baseline_records_sha256=hashlib.sha256(reference.read_bytes()).hexdigest())
            assert hashlib.sha256(reference.read_bytes()).hexdigest()==cfg['baseline_records_sha256']
            cfg.update(status='frozen',pending_agreement=[],code_commit=COMMIT,prompts_path='inputs.jsonl',
                       environment_notes='A execution; AC connected; GPU <=10% across three pre-run samples; same .venv-m0; see environment-before.json. C synchronized B call and complete outer preparation timing unchanged; each physical batch counted once.')
            folder=BASE/name
            folder.mkdir()
            (folder/'inputs.jsonl').write_bytes(inputs)
            (folder/'template.source.json').write_bytes(source.read_bytes())
            save(folder/'config.json',cfg)
            save(folder/'environment-before.json',env)
            read_config(folder/'config.json')
            if (BASE/'pause-after-current.flag').exists():
                state('paused_by_user_before_launch',completed=completed,next_job=name)
                return
            state('running',completed=completed,current_job=name)
            print('RUNNING',name,flush=True)
            with (folder/'console.log').open('xb') as out:
                result=subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.run_experiment',
                     str(folder/'config.json'),'--output',str(folder/'records.jsonl')],cwd=REPO,stdout=out,stderr=subprocess.STDOUT)
            save(folder/'exit-code.json',result.returncode)
            if result.returncode:
                archive(folder)
                raise RuntimeError(name+' failed; preserved, no automatic rerun')
            summary=summarize(folder/'records.jsonl')
            save(folder/'summary.json',summary)
            with (folder/'comparison.txt').open('xb') as out:
                compared=subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.compare_m2',
                    str(reference),str(folder/'records.jsonl')],cwd=REPO,stdout=out,stderr=subprocess.STDOUT)
            save(folder/'comparison-exit.json',compared.returncode)
            archive(folder)
            if compared.returncode:
                raise RuntimeError(name+' comparison failed; retained for review')
            completed.append(dict(name=name,run_id=summary['run_id']))
            print('COMPLETED',name,summary['run_id'],flush=True)
        state('completed',completed=completed,final_A_review='pending')
        print('E04_E05_ALL_COMPLETED',flush=True)
    except Exception as exc:
        state('stopped_needs_review',completed=completed,error=f'{type(exc).__name__}: {exc}')
        raise


if __name__=='__main__':
    run()
