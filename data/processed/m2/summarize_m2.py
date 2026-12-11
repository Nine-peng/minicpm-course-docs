"""Rebuild M2 tables and optional figures from archived JSONL; never loads models."""
import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
FIRST = 'logs/m2-first-batch/20261211'
BATCH = 'logs/m2-batch-experiments/20261211'
PATHS = {
    'E00': 'data/raw/m1-e00/20261209/performance/records.jsonl',
    'INT8': f'{FIRST}/e01-int8-performance/records.jsonl',
    'NF4': f'{FIRST}/e01-nf4-performance/records.jsonl',
    'E02': f'{FIRST}/e02-fp16-cache-off/records.jsonl',
    'E04': f'{BATCH}/e04-fp16-batch2-original/records.jsonl',
    'E05': f'{BATCH}/e05-fp16-batch2-length/records.jsonl',
}
PEAKS = ('peak_rss_mib','peak_cuda_allocated_mib','peak_cuda_reserved_mib')


def read(relative):
    path = ROOT/relative
    raw = path.read_bytes()
    rows = [json.loads(line) for line in raw.decode('utf-8-sig').splitlines() if line.strip()]
    assert rows[-1]['kind']=='complete' and rows[-1]['status']=='ok'
    return rows, hashlib.sha256(raw).hexdigest()


def save(name, data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def summarize():
    reports = {}
    requests = {}
    diffs = {}
    for label, path in PATHS.items():
        rows, digest = read(path)
        head=rows[0]
        selected=[r for r in rows if r.get('kind')=='request' and r['purpose']=='performance']
        assert len(selected)==480 and all(r['status']=='ok' for r in selected)
        by_key={(r['repeat'],r['request_id']):r for r in selected}
        assert len(by_key)==480
        requests[label]=by_key
        rounds=[]
        for repeat in range(1,6):
            req=[r for r in selected if r['repeat']==repeat]
            batches=req if label=='E00' else [r for r in rows if r.get('kind')=='batch'
                                             and r['purpose']=='performance' and r['repeat']==repeat]
            assert len(req)==96 and len(batches)==(48 if label in ('E04','E05') else 96)
            tokens=sum(r['generated_tokens'] for r in req)
            wall=sum(r['call_wall_ms'] for r in batches)
            prep=None if label=='E00' else next(r['prepare_ms'] for r in rows if r.get('kind')=='plan'
                                               and r['purpose']=='performance' and r['repeat']==repeat)
            padding=None if label=='E00' else sum(r['padding_tokens'] for r in batches)
            positions=None if label=='E00' else sum(r['padded_length']*r['size'] for r in batches)
            rounds.append(dict(repeat=repeat,generated_tokens=tokens,call_wall_ms=wall,
                call_tokens_per_s=1000*tokens/wall,prepare_ms=prep,
                including_preparation_tokens_per_s=None if prep is None else 1000*tokens/(wall+prep),
                padding_tokens=padding,padding_ratio=None if positions is None else padding/positions,
                **{key:max(r[key] for r in batches) for key in PEAKS}))
        fields=('call_tokens_per_s','including_preparation_tokens_per_s','prepare_ms','padding_tokens','padding_ratio')
        stats={}
        for field in fields:
            values=[r[field] for r in rounds if r[field] is not None]
            stats[field]=dict(n=len(values),mean=mean(values) if values else None,
                              stdev=stdev(values) if len(values)>1 else None)
        reports[label]=dict(path=path,run_id=head['run_id'],code_commit=head['config']['code_commit'],
             records_sha256=digest,rounds=rounds,statistics=stats,
             generated_tokens=sum(r['generated_tokens'] for r in rounds),
             peaks={key:max(r[key] for r in rounds) for key in PEAKS})
        if label!='E00':
            baseline='E04' if label=='E05' else 'E00'
            reference=reports[baseline]
            cfg=head['config']
            assert (cfg['baseline_run_id'],cfg['baseline_code_commit'],cfg['baseline_records_sha256']) == (
                reference['run_id'],reference['code_commit'],reference['records_sha256'])
            old=requests[baseline]
            assert old.keys()==by_key.keys()
            changed=[]
            for key,new in by_key.items():
                before=old[key]
                assert before['prompt_tokens']==new['prompt_tokens']
                if before['text']!=new['text']:
                    changed.append(dict(repeat=key[0],request_id=key[1],baseline_text=before['text'],
                        candidate_text=new['text'],baseline_tokens=before['generated_tokens'],
                        candidate_tokens=new['generated_tokens'],baseline_stop=before['finish_reason'],
                        candidate_stop=new['finish_reason']))
            diffs[label]=dict(baseline=baseline,changed_outputs=len(changed),
                             unique_request_ids=sorted({r['request_id'] for r in changed}),changes=changed)
            metric='including_preparation_tokens_per_s' if label=='E05' else 'call_tokens_per_s'
            reports[label]['comparison']=dict(baseline=baseline,metric=metric,
                observed_change_percent=(stats[metric]['mean']/reference['statistics'][metric]['mean']-1)*100,
                changed_outputs=len(changed),changed_unique_requests=len(diffs[label]['unique_request_ids']))
            prior=json.loads((ROOT/path).with_name('summary.json').read_bytes())
            assert math.isclose(stats['call_tokens_per_s']['mean'],prior['statistics']['batch_tokens_per_s']['mean'])
    quality={}
    for label,path in [('FP16','logs/m1-quality-v3-full/20261210/full520.jsonl'),
                       ('INT8',f'{FIRST}/e01-int8-quality/records.jsonl'),
                       ('NF4',f'{FIRST}/e01-nf4-quality/records.jsonl')]:
        rows,digest=read(path)
        req=[r for r in rows if r.get('kind')=='request' and r['purpose']=='quality']
        assert len(req)==520
        correct=sum(r['score'] for r in req)
        failed=sum(r['status']!='ok' for r in req)
        invalid=sum(r['status']=='ok' and not r['prediction_valid'] for r in req)
        quality[label]=dict(path=path,run_id=rows[0]['run_id'],records_sha256=digest,
            correct=correct,accuracy=correct/520,failures=failed,invalid_outputs=invalid,
            valid_wrong=520-correct-failed-invalid,
            option_distribution={x:sum(r['prediction_option']==x for r in req) for x in 'ABCD'})
    save('summary.json',dict(performance=reports,quality=quality))
    save('output-differences.json',diffs)
    return reports,quality


def plots(performance,quality):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'svg.hashsalt':'minicpm-m2','savefig.dpi':180})
    target=ROOT/'figures/m2';target.mkdir(parents=True,exist_ok=True)
    def export(fig,name):
        fig.savefig(target/f'{name}.png',bbox_inches='tight')
        fig.savefig(target/f'{name}.svg',bbox_inches='tight',metadata={'Date':None})
        plt.close(fig)
    labels=['FP16 b1','INT8 b1','NF4 b1','Cache off b1','FP16 b2','Bucket b2']
    keys=list(PATHS)
    colors=['#526779','#c48332','#238b8d','#a3657f','#3166ac','#608f4a']
    fig,axes=plt.subplots(1,2,figsize=(12,4.4),layout='constrained')
    rates=[performance[k]['statistics']['call_tokens_per_s']['mean'] for k in keys]
    errors=[performance[k]['statistics']['call_tokens_per_s']['stdev'] for k in keys]
    axes[0].bar(range(6),rates,yerr=errors,capsize=4,color=colors)
    axes[0].set(ylabel='Generated tokens / synchronized B-call second',title='Observed call throughput (mean ± sample SD, n=5)',ylim=(0,46))
    for i,value in enumerate(rates):axes[0].text(i,value+errors[i]+1,f'{value:.2f}',ha='center',fontsize=9)
    memory=[performance[k]['peaks']['peak_cuda_allocated_mib'] for k in keys]
    axes[1].bar(range(6),memory,color=colors)
    axes[1].set(ylabel='MiB',title='CUDA allocated peak (max over formal rounds)',ylim=(0,2550))
    for i,value in enumerate(memory):axes[1].text(i,value+55,f'{value:.0f}',ha='center',fontsize=9)
    for ax in axes:ax.set_xticks(range(6),labels,rotation=30,ha='right')
    fig.supxlabel('Fixed 96 prompts, 64-token cap. Output differences retained; no claim of equal quality or independent request latency.',fontsize=9)
    export(fig,'performance-memory')
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout='constrained')
    for ax,field,title,ylabel in zip(axes,
        ['including_preparation_tokens_per_s','padding_tokens','prepare_ms'],
        ['Throughput including preparation','Input padding per round','Full preparation per round'],
        ['tokens/s','padding tokens','ms']):
        stats=[performance[k]['statistics'][field] for k in ('E04','E05')]
        vals=[s['mean'] for s in stats];errs=[s['stdev'] for s in stats]
        ax.bar([0,1],vals,yerr=errs,capsize=4,color=[colors[4],colors[5]])
        ax.set_xticks([0,1],['Original b2','Bucket b2'])
        ax.set(title=title,ylabel=ylabel,ylim=(0,max(v+e for v,e in zip(vals,errs))*1.25))
        for i,v in enumerate(vals):ax.text(i,v+errs[i]+ax.get_ylim()[1]*.025,f'{v:.2f}',ha='center')
    fig.supxlabel('Same FP16/cache-on workload and batch size. Less padding did not yield higher measured throughput.',fontsize=9)
    export(fig,'bucketing-cost')
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    qkeys=list(quality);acc=[quality[k]['accuracy']*100 for k in qkeys]
    axes[0].bar(range(3),acc,color=colors[:3]);axes[0].set_xticks(range(3),qkeys)
    axes[0].axhline(125/520*100,color='#7a3636',linestyle='--',label='Always A on this subset: 24.04%')
    axes[0].set(title='Constrained single-option accuracy',ylabel='Correct / fixed 520 (%)',ylim=(0,35))
    for i,k in enumerate(qkeys):axes[0].text(i,acc[i]+1,f"{quality[k]['correct']}/520",ha='center')
    axes[0].legend(fontsize=8,loc='upper right')
    bottom=[0,0,0]
    for option,color in zip('ABCD',['#526779','#238b8d','#c48332','#a3657f']):
        vals=[quality[k]['option_distribution'][option] for k in qkeys]
        axes[1].bar(range(3),vals,bottom=bottom,label=option,color=color)
        bottom=[a+b for a,b in zip(bottom,vals)]
    axes[1].set_xticks(range(3),qkeys);axes[1].set(title='Answer-option distribution',ylabel='Questions',ylim=(0,580))
    axes[1].legend(ncol=4,loc='upper center')
    fig.supxlabel('One full run per precision; invalid=0, failures=0. Strong option-A bias limits generalization.',fontsize=9)
    export(fig,'quality-options')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plots',action='store_true')
    args=parser.parse_args()
    reports,quality=summarize()
    if args.plots:plots(reports,quality)
    print(json.dumps({k:v.get('comparison') for k,v in reports.items()},indent=2))
