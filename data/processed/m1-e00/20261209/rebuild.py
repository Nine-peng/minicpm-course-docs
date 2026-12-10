"""Rebuild compact E00 reports from archived rows; never loads a model.

Run from any directory: python path/to/rebuild.py
C's per-request reports are archived alongside the original JSONL.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import statistics


HERE = Path(__file__).resolve().parent
RAW = HERE.parents[2] / 'raw' / 'm1-e00' / '20261209'


def describe(values):
    return dict(n=len(values), mean=statistics.mean(values),
                median=statistics.median(values),
                stdev=statistics.stdev(values) if len(values) > 1 else None,
                minimum=min(values), maximum=max(values))


def report(purpose):
    path = RAW / purpose / 'records.jsonl'
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]
    if rows[-1].get('kind') != 'complete' or rows[-1]['status'] != 'ok':
        raise ValueError(f'{purpose}: run did not complete successfully')
    all_requests = [r for r in rows if r.get('kind') == 'request']
    measured = [r for r in all_requests if r['purpose'] == purpose]
    cfg = rows[0]['config']
    if len(measured) != cfg['expected_samples'] * cfg['repeat_runs']:
        raise ValueError(f'{purpose}: incomplete measured sample count')
    rounds = defaultdict(list)
    for row in measured:
        rounds[row['repeat']].append(row)
    round_stats = []
    for number, group in sorted(rounds.items()):
        ok = [r for r in group if r['status'] == 'ok']
        tokens = sum(r['generated_tokens'] for r in ok)
        total_ms = sum(r['call_wall_ms'] for r in ok)
        round_stats.append(dict(repeat=number, requests=len(group),
                                failures=len(group)-len(ok), generated_tokens=tokens,
                                summed_call_ms=total_ms,
                                weighted_tokens_per_s=tokens*1000/total_ms,
                                mean_call_ms=total_ms/len(ok)))
    ok = [r for r in measured if r['status'] == 'ok']
    mismatches = [dict(purpose=r['purpose'], repeat=r['repeat'], request_id=r['request_id'])
                  for r in all_requests if r['status'] == 'ok' and
                  len(r.get('b_token_diagnostics', {}).get('token_events', [])) != r['generated_tokens']]
    result = dict(run_id=rows[0]['run_id'], code_commit=cfg['code_commit'],
                  records_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  warmup_requests=sum(r['purpose'] == 'warmup' for r in all_requests),
                  measured_requests=len(measured), failures=len(measured)-len(ok),
                  event_sources=dict(Counter(r.get('event_source') for r in all_requests)),
                  event_count_mismatches=mismatches,
                  official_token_metrics_present=sum(any(r.get(k) is not None for k in
                      ('ttft_ms', 'request_latency_ms', 'decode_tokens_per_s')) for r in all_requests),
                  sync_wait_ms_all=sum(r.get('sync_total_ms') or 0 for r in all_requests),
                  sync_wait_ms_measured=sum(r.get('sync_total_ms') or 0 for r in measured),
                  rounds=round_stats,
                  round_throughput=describe([r['weighted_tokens_per_s'] for r in round_stats]),
                  round_mean_call_ms=describe([r['mean_call_ms'] for r in round_stats]),
                  pooled_call_ms=describe([r['call_wall_ms'] for r in ok]),
                  peak_memory_mib={k:max(r[k] for r in ok) for k in
                      ('peak_rss_mib', 'peak_cuda_allocated_mib', 'peak_cuda_reserved_mib')},
                  stop_reasons=dict(Counter(r['finish_reason'] for r in ok)),
                  limits='call wall time includes B tokenization/generation/decode; token timings diagnostic only; pooled request variation includes different prompts')
    if purpose == 'quality':
        subjects = defaultdict(list)
        for row in measured:
            subjects[row['subject']].append(row)
        per_subject = {}
        for subject, group in sorted(subjects.items()):
            correct = sum(r.get('score') == 1 for r in group)
            per_subject[subject] = dict(n=len(group), correct=correct, accuracy=correct/len(group),
                invalid_outputs=sum(r['status']=='ok' and r.get('prediction_valid') is False for r in group),
                failures=sum(r['status']!='ok' for r in group))
        correct = sum(r.get('score') == 1 for r in measured)
        valid = sum(r.get('prediction_valid') is True for r in measured)
        result['quality'] = dict(denominator=len(measured), correct=correct,
            accuracy=correct/len(measured), valid_outputs=valid, valid_answer_rate=valid/len(measured),
            invalid_outputs=sum(r['status']=='ok' and r.get('prediction_valid') is False for r in measured),
            subject_macro_accuracy=statistics.mean(r['accuracy'] for r in per_subject.values()),
            subjects=per_subject)
    else:
        by_request = defaultdict(set)
        for row in measured:
            by_request[row['request_id']].add((row['text'], row['generated_tokens'], row['finish_reason']))
        result['requests_with_different_outputs_across_rounds'] = [k for k,v in by_request.items() if len(v)>1]
    return result


if __name__ == '__main__':
    result = {purpose:report(purpose) for purpose in ('performance', 'quality')}
    (HERE / 'compact-summary.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({p:{k:v for k,v in r.items() if k not in ('rounds','quality')} for p,r in result.items()}, indent=2))
