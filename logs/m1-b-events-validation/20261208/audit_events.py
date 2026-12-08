"""Audit raw event structure and compare outputs with the earlier no-event run.

This checks callback compatibility, not validity of the raw timing as TTFT.
Run: python audit_events.py new.jsonl earlier.jsonl > event-audit.json
"""
import hashlib
import json
import math
import sys
from pathlib import Path


def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(current, previous):
    rows, old_rows = read(current), read(previous)
    reference = {r["request_id"]: r for r in old_rows if r.get("purpose") == "validation"}
    requests = [r for r in rows if r.get("kind") == "request"]
    require(rows[-1]["status"] == "ok" and rows[-1]["failures"] == 0, "Run failed")
    require(len(requests) == 6, "Expected 3 warmup and 3 validation requests")
    checks = []
    for row in requests:
        label = f"{row['purpose']}/{row['request_id']}"
        raw = row["b_token_diagnostics"]
        require(row["status"] == "ok" and not row["b_warnings"], f"Warnings/errors: {label}")
        require(raw["measurement_status"] == "diagnostic_only", f"Metric promoted: {label}")
        require(raw["event_source"] == "logits_processor", f"Callback missing: {label}")
        events = raw["token_events"]
        count = row["generated_tokens"]
        require(len(events) == count > 0, f"Event/token count mismatch: {label}")
        times = [e["time_ms"] for e in events]
        require([e["index"] for e in events] == list(range(count)), f"Bad indices: {label}")
        require(all(type(t) in (int, float) and math.isfinite(t) and t >= 0 for t in times)
                and times == sorted(times), f"Bad timestamps: {label}")
        require(raw["ttft_ms"] == times[0] and raw["request_latency_ms"] == times[-1],
                f"Raw endpoints mismatch: {label}")
        expected = (count - 1) * 1000 / (times[-1] - times[0]) if count > 1 and times[-1] > times[0] else None
        actual = raw["decode_tokens_per_s"]
        require(actual is None if expected is None else isinstance(actual, (int, float))
                and math.isclose(actual, expected), f"Raw arithmetic mismatch: {label}")
        require(all(row[name] is None for name in ("ttft_ms", "request_latency_ms", "decode_tokens_per_s")),
                f"Unapproved timing reported as formal metric: {label}")
        require(raw["stop_reason"] == row["finish_reason"], f"Stop mismatch: {label}")
        old = reference[row["request_id"]]
        same = all(row[key] == old[key] for key in
                   ("text", "prompt_tokens", "generated_tokens", "finish_reason", "status"))
        require(same, f"Output differs from previous no-event validation: {label}")
        checks.append(dict(purpose=row["purpose"], request_id=row["request_id"],
                           generated_tokens=count, captured_events=len(events),
                           finish_reason=row["finish_reason"], matches_previous_output=same))
    return dict(status="passed", run_id=rows[0]["run_id"], code_commit=rows[0]["config"]["code_commit"],
                previous_run_id=old_rows[0]["run_id"],
                record_sha256=hashlib.sha256(current.read_bytes()).hexdigest(),
                checks=checks, total_events=sum(c["captured_events"] for c in checks),
                limitation="Previous run used earlier inference code. This is output regression evidence, "
                           "not a same-code capture-on/off performance experiment. Raw timing remains diagnostic only.")


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]), Path(sys.argv[2])), ensure_ascii=False, indent=2))
