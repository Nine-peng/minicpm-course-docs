"""Execute the exact prepared Markdown snippet once; no benchmark loop."""
import hashlib
import importlib.metadata
import json
import platform
import re
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

root = Path(__file__).resolve().parent
record = root / "validation-local-snapshot.json"
if record.exists():
    raise SystemExit("Validation record already exists; do not overwrite or rerun.")
section = root / "section.md"
code = re.findall(r"```python\n(.*?)\n```", section.read_text(encoding="utf-8"), re.S)
assert len(code) == 1
source = code[0]
checkpoint = Path(sys.argv[1]).resolve(strict=True)
replacement = 'model_path = ' + repr(str(checkpoint))
assert source.count('model_path = "openbmb/MiniCPM5-1B"') == 1
execution_source = source.replace('model_path = "openbmb/MiniCPM5-1B"', replacement, 1)
report = {
    "kind": "single_batch_documentation_function_check",
    "started_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
    "upstream_base": "8f2016e2220fd2c97ac4063d7cf5579dedd69034",
    "section_sha256": hashlib.sha256(section.read_bytes()).hexdigest(),
    "python_snippet_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
    "executed_snippet_sha256": hashlib.sha256(execution_source.encode("utf-8")).hexdigest(),
    "configuration_override": {"model_path": str(checkpoint)},
    "snapshot_revision": checkpoint.name,
    "python": platform.python_version(),
    "versions": {p: importlib.metadata.version(p) for p in ("torch", "transformers", "accelerate")},
    "ci_run": False,
    "benchmark": False,
    "generation_calls_planned": 1,
}
try:
    import torch
    assert torch.cuda.is_available(), "This verification requires the existing GPU environment"
    torch.manual_seed(42)
    report.update(seed=42, gpu=torch.cuda.get_device_name(0), cuda_runtime=torch.version.cuda)
    namespace = {"__name__": "__main__"}
    exec(compile(execution_source, str(section), "exec"), namespace)
    model, tok, inputs, outputs = [namespace[k] for k in ("model", "tokenizer", "inputs", "outputs")]
    mask = inputs["attention_mask"]
    ids = inputs["input_ids"]
    width = ids.shape[1]
    lengths = mask.sum(dim=1).tolist()
    actual = outputs[:, width:]
    texts = [tok.decode(row, skip_special_tokens=True) for row in actual]
    direct = [tok.apply_chat_template(
        [{"role": "user", "content": prompt}], tokenize=True,
        add_generation_prompt=True, enable_thinking=False, return_dict=False,
    ) for _, prompt in namespace["requests"]]
    checks = {
        "two_different_input_lengths": len(lengths) == 2 and lengths[0] != lengths[1],
        "left_padding_and_last_position_valid": tok.padding_side == "left" and all(
            row.tolist() == [0] * (width - length) + [1] * length for row, length in zip(mask, lengths)),
        "template_tokens_not_duplicated": all(
            ids[i][mask[i].bool()].tolist() == direct[i] for i in range(2)),
        "two_output_rows": outputs.shape[0] == 2,
        "prompt_prefix_preserved": torch.equal(outputs[:, :width], ids),
        "two_nonempty_decoded_outputs": len(texts) == 2 and all(t.strip() for t in texts),
        "request_order": [request_id for request_id, _ in namespace["requests"]] == ["q1", "q2"],
        "cuda_parameters": {str(p.device) for p in model.parameters()} == {"cuda:0"},
        "bf16_floating_parameters": {str(p.dtype) for p in model.parameters() if p.is_floating_point()} == {"torch.bfloat16"},
    }
    report.update(
        checks=checks, passed=all(checks.values()), input_lengths=lengths,
        padded_input_width=width, generated_tensor_width=int(actual.shape[1]),
        model_revision=getattr(model.config, "_commit_hash", None),
        tokenizer_revision=tok.init_kwargs.get("_commit_hash"),
        hf_device_map={k: str(v) for k, v in getattr(model, "hf_device_map", {}).items()},
        outputs=[{"request_id": request_id, "text": text} for (request_id, _), text in zip(namespace["requests"], texts)],
        generation_calls_completed=1,
    )
    if not report["passed"]:
        raise AssertionError("Snippet functional checks failed")
except Exception:
    report.update(passed=False, error=traceback.format_exc())
finally:
    report["finished_at"] = datetime.now(timezone(timedelta(hours=8))).isoformat()
    with record.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if report.get("passed") else 1)
