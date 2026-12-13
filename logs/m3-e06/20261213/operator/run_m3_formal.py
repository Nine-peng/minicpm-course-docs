"""Run the two not-yet-started E06 jobs once; archive evidence incrementally."""
import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from run_m2_batch_experiments import environment

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'MiniCPM'
BASE=REPO/'course/results/m3-e06-20261213'
ARCHIVE=ROOT/'minicpm-course-docs/logs/m3-e06/20261213'
SHA='f5fa6eaf2ee9d145c706b4a795582ace7067e5f9'
sys.path.insert(0,str(REPO))
from course.src.measurement.contract import read_config
from course.src.measurement.records import summarize


def save(path,value,exclusive=True):
    with path.open('x' if exclusive else 'w',encoding='utf-8',newline='\n') as out:
        out.write(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def state(status,**fields):
    value=dict(status=status,updated_utc=datetime.now(timezone.utc).isoformat(),code_commit=SHA,**fields)
    for folder in (BASE,ARCHIVE): save(folder/'formal-status.json',value,False)


def archive(folder):
    target=ARCHIVE/folder.name
    target.mkdir(exist_ok=True)
    for source in folder.iterdir():
        if not source.is_file():continue
        dest=target/source.name
        if dest.exists():
            assert dest.read_bytes()==source.read_bytes(),f'Refusing to change archived {dest}'
        else:shutil.copyfile(source,dest)
    save(target/'SHA256.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in sorted(target.iterdir()) if p.is_file() and p.name!='SHA256.json'},False)


def main():
    os.environ.update(HF_HOME=str(ROOT/'.hf-cache'),HF_HUB_OFFLINE='1',
                      TEMP=str(ROOT/'.m0-setup/tmp'),TMP=str(ROOT/'.m0-setup/tmp'))
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==SHA
    assert not subprocess.check_output(['git','status','--porcelain','--','course/src','course/scripts','course/configs'],cwd=REPO,text=True).strip()
    smoke=json.loads((BASE/'smoke/A-smoke-review.json').read_bytes())
    assert smoke['passed'] and smoke['code_commit']==SHA and smoke['legal_quality_answers']==4
    # Fail before doing any work if a job already ran. Never replay the queue.
    assert all(not (BASE/p/'records.jsonl').exists() for p in ('performance','quality'))
    completed=[]
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        for purpose in ('performance','quality'):
            if (BASE/'pause-after-current.flag').exists():
                state('paused_by_user',completed=completed,next_job=purpose);return
            state('checking_conditions',completed=completed,current_job=purpose)
            env=environment()
            folder=BASE/purpose
            cfg,_,_=read_config(folder/'config.json')
            assert cfg['code_commit']==SHA
            assert all(env['packages'][k]==v for k,v in {'torch':'2.10.0+cu128','transformers':'5.24.1','accelerate':'1.16.0','bitsandbytes':'0.50.2','psutil':'7.2.2'}.items())
            save(folder/'environment-before.json',env)
            if (BASE/'pause-after-current.flag').exists():
                state('paused_by_user',completed=completed,next_job=purpose);return
            state('running',completed=completed,current_job=purpose)
            print('RUNNING',purpose,env['utc'],env['gpu_samples'],flush=True)
            with (folder/'console.log').open('xb') as out:
                run=subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.run_experiment',
                    str(folder/'config.json'),'--output',str(folder/'records.jsonl')],cwd=REPO,stdout=out,stderr=subprocess.STDOUT)
            save(folder/'exit-code.json',dict(exit_code=run.returncode,ended_utc=datetime.now(timezone.utc).isoformat()))
            if run.returncode:
                archive(folder);raise RuntimeError(purpose+' failed; no automatic retry')
            report=summarize(folder/'records.jsonl')
            save(folder/'summary.json',report)
            with (folder/'compare_e06.json').open('xb') as out, (folder/'compare_e06.stderr.log').open('xb') as err:
                compared=subprocess.run([sys.executable,'-B','-X','utf8','-m','course.scripts.compare_e06',
                    str(folder/'records.jsonl'),'--docs-root',str(ROOT/'minicpm-course-docs'),
                    '--index',str(BASE/'references.json')],cwd=REPO,stdout=out,stderr=err)
            save(folder/'comparison-exit.json',dict(exit_code=compared.returncode))
            archive(folder)
            if compared.returncode:raise RuntimeError(purpose+' comparison failed; preserve model result')
            completed.append(dict(purpose=purpose,run_id=report['run_id']))
            print('COMPLETED',purpose,report['run_id'],flush=True)
        state('completed',completed=completed,final_review='pending')
        print('ALL_FORMAL_COMPLETED',flush=True)
    except Exception as exc:
        state('stopped_needs_review',completed=completed,error=f'{type(exc).__name__}: {exc}')
        raise
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


if __name__=='__main__':main()
