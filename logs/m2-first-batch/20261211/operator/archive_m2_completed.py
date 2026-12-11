"""Archive completed first-batch runs without invoking models or rerunning validation."""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'MiniCPM/course/results/m2-first-batch-20261211'
DOCS = ROOT/'minicpm-course-docs'
TARGET = DOCS/'logs/m2-first-batch/20261211'


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')


def rows(path):
    with path.open(encoding='utf-8') as stream:
        return [json.loads(line) for line in stream]


results = []
for source in sorted(SOURCE.iterdir()):
    if not source.is_dir() or not (source/'comparison-exit.json').exists():
        continue
    assert json.loads((source/'exit-code.json').read_bytes()) == 0
    assert json.loads((source/'comparison-exit.json').read_bytes()) == 0
    report = json.loads((source/'summary.json').read_bytes())
    assert report['status'] == 'ok' and report['failures'] == 0
    target = TARGET/source.name
    target.mkdir(exist_ok=True)
    for file in source.iterdir():
        if not file.is_file():
            continue
        dest = target/file.name
        if dest.exists():
            assert dest.read_bytes() == file.read_bytes(), f'Archived original differs: {dest}'
        else:
            shutil.copyfile(file, dest)
    cfg = report['config']
    item = dict(name=source.name, run_id=report['run_id'], code_commit=cfg['code_commit'],
                status=report['status'], failures=report['failures'],
                records_sha256=hashlib.sha256((target/'records.jsonl').read_bytes()).hexdigest())
    actual = rows(target/'records.jsonl')
    refpath = DOCS / ('logs/m1-quality-v3-full/20261210/full520.jsonl' if cfg['purpose']=='quality'
                     else 'data/raw/m1-e00/20261209/performance/records.jsonl')
    reference = rows(refpath)
    def outputs(records):
        return {(r['repeat'],r['request_id']):r for r in records
                if r.get('kind')=='request' and r['purpose'] != 'warmup'}
    old, new = outputs(reference), outputs(actual)
    assert old.keys() == new.keys()
    changed = [key for key in old if old[key]['text'] != new[key]['text']]
    item['changed_outputs'] = len(changed)
    item['compared_outputs'] = len(old)
    item['changed_request_ids'] = sorted({key[1] for key in changed})
    item['generated_tokens'] = sum(r['generated_tokens'] for r in new.values())
    if cfg['purpose'] == 'quality':
        q = report['quality']
        item['quality'] = q
        item['accuracy_delta_pp'] = (q['accuracy']-133/520)*100
        item['quality_candidate_threshold_passed'] = (
            q['correct'] >= 123 and q['invalid_outputs'] == 0 and q['failures'] == 0)
    else:
        item['statistics'] = report['statistics']
        peak_keys = ('peak_rss_mib','peak_cuda_allocated_mib','peak_cuda_reserved_mib')
        item['max_peaks_mib'] = {key:max(r[key] for r in report['rounds']) for key in peak_keys}
        by_round = {}
        for row in old.values():
            by_round.setdefault(row['repeat'], []).append(row)
        baseline_rates = [1000*sum(r['generated_tokens'] for r in group)/sum(r['call_wall_ms'] for r in group)
                          for group in by_round.values()]
        item['baseline_mean_tokens_per_s'] = sum(baseline_rates)/len(baseline_rates)
        item['observed_throughput_change_percent'] = (
            report['statistics']['batch_tokens_per_s']['mean']/item['baseline_mean_tokens_per_s']-1)*100
        item['outputs_need_review'] = bool(changed and cfg['experiment_id']=='E02')
    save(target/'analysis.json', item)
    hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(target.iterdir())
              if p.is_file() and p.name != 'SHA256.json'}
    save(target/'SHA256.json', hashes)
    results.append(item)
save(TARGET/'completed-results.json', results)
print(json.dumps(results, ensure_ascii=False, indent=2))
