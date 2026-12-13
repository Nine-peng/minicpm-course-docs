"""Resolve the harness return-type mismatch without loading a model or generating."""
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from transformers import AutoTokenizer

root = Path(__file__).resolve().parent
previous_path = root / "validation-local-snapshot.json"
previous = json.loads(previous_path.read_text(encoding="utf-8"))
section = root / "section.md"
assert hashlib.sha256(section.read_bytes()).hexdigest() == previous["section_sha256"]
assert previous["generation_calls_completed"] == 1
assert [name for name, ok in previous["checks"].items() if not ok] == ["template_tokens_not_duplicated"]
tok = AutoTokenizer.from_pretrained(previous["configuration_override"]["model_path"])
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
# Extract only the literal requests assignment, not the runnable model snippet.
import ast
code = re.findall(r"```python\n(.*?)\n```", section.read_text(encoding="utf-8"), re.S)[0]
tree = ast.parse(code)
requests = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "requests" for t in n.targets))
messages = [[{"role": "user", "content": prompt}] for _, prompt in requests]
texts = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, enable_thinking=False)
         for m in messages]
encoded = tok(texts, padding=True, add_special_tokens=False)
default_returns = [tok.apply_chat_template(m, tokenize=True, add_generation_prompt=True,
                                          enable_thinking=False) for m in messages]
direct = [tok.apply_chat_template(m, tokenize=True, add_generation_prompt=True,
                                 enable_thinking=False, return_dict=False) for m in messages]
checks = []
for i, (request_id, _) in enumerate(requests):
    row = [token for token, keep in zip(encoded["input_ids"][i], encoded["attention_mask"][i]) if keep]
    checks.append({"request_id": request_id, "default_return_type": type(default_returns[i]).__name__,
                   "matches_explicit_token_list": row == direct[i],
                   "matches_default_input_ids": row == default_returns[i]["input_ids"],
                   "length_matches_gpu_run": len(row) == previous["input_lengths"][i],
                   "input_ids": row})
passed = all(c["matches_explicit_token_list"] and c["matches_default_input_ids"]
             and c["length_matches_gpu_run"] for c in checks)
report = {
    "reviewed_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
    "passed": passed, "additional_generation_calls": 0, "model_loaded": False,
    "reason": "Transformers 5.24.1 returned BatchEncoding by default; the harness compared it with a list. Explicit return_dict=False or extracting input_ids yields identical token IDs.",
    "prior_run_record_sha256": hashlib.sha256(previous_path.read_bytes()).hexdigest(),
    "prior_process_exit_code": 1,
    "prior_generation_calls_completed": 1,
    "prior_other_functional_checks_passed": True,
    "section_sha256": previous["section_sha256"], "tokenizer_checks": checks,
    "ci_run": False, "benchmark": False,
}
with (root / "validation-review.json").open("x", encoding="utf-8") as stream:
    json.dump(report, stream, ensure_ascii=False, indent=2)
    stream.write("\n")
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if passed else 1)
