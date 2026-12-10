"""Offline summary of the single v3 quality run; never executes a model."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

COMMIT = 'b4c0e81ec22e24a9ec5a0adc5d809d603440c38f'
BUNDLE = Path(__file__).resolve().parent
path = BUNDLE / 'full520.jsonl'
records = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
assert records[-1]['kind'] == 'complete', 'Incomplete run; retain evidence'
rows = [r for r in records if r.get('kind') == 'request']
inputs = [json.loads(line) for line in (BUNDLE / 'inputs.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(rows) == len({r['request_id'] for r in rows}) == 520
assert {r['request_id'] for r in rows} == {r['request_id'] for r in inputs}
assert records[0]['config']['code_commit'] == COMMIT
review = json.loads((BUNDLE / 'review.jsonl').read_text(encoding='utf-8-sig'))
assert 'error' not in review, review


def statistics(group):
    failures = sum(r['status'] != 'ok' for r in group)
    invalid = sum(r['status'] == 'ok' and not r['prediction_valid'] for r in group)
    correct = sum(r['score'] for r in group)
    valid_wrong = sum(r['status'] == 'ok' and r['prediction_valid'] and r['score'] == 0 for r in group)
    distribution = Counter(r['prediction_option'] for r in group if r['status'] == 'ok' and r['prediction_valid'])
    assert correct + valid_wrong + invalid + failures == len(group)
    return dict(denominator=len(group), correct=correct, accuracy=correct / len(group),
                valid_wrong=valid_wrong, invalid_outputs=invalid, inference_failures=failures,
                option_distribution={o: distribution[o] for o in 'ABCD'})


stats = statistics(rows)
assert stats['correct'] == review['quality']['correct']
subjects = defaultdict(list)
for row in rows:
    subjects[row['subject']].append(row)
summary = dict(code_commit=COMMIT, run_id=records[0]['run_id'],
               record_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
               config_sha256=hashlib.sha256((BUNDLE / 'config.json').read_bytes()).hexdigest(),
               protocol=records[0]['config']['quality_protocol'],
               machine_id=records[0]['config']['machine_id'], gpu_name=records[0]['gpu_name'],
               quality=stats, review_passed=True,
               finish_reasons=dict(Counter(r.get('finish_reason') for r in rows)),
               generated_tokens=dict(Counter(str(r.get('generated_tokens')) for r in rows)),
               reference_distribution=dict(Counter(r['reference_answer'] for r in rows)),
               subjects={k: statistics(v) for k, v in sorted(subjects.items())},
               limitation='Accuracy applies to this fixed 520-question subset and constrained one-token protocol; not general unconstrained model quality. Quality timing does not replace performance E00.')
(BUNDLE / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({k: v for k, v in summary.items() if k != 'subjects'}, ensure_ascii=False, indent=2))
