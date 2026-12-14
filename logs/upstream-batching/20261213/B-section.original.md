## Batch inference (multiple prompts of different lengths)

Decoder-only batching needs **left padding**: each row must end at the same column so generated tokens line up. Pass `attention_mask` to `generate`, and slice the output by the padded input width rather than by each row's real length.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_path = "openbmb/MiniCPM5-1B"  # or openbmb/MiniCPM5-2B
tokenizer = AutoTokenizer.from_pretrained(model_path)
tokenizer.padding_side = "left"
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.bfloat16,
    device_map="auto",
).eval()

requests = [
    ("q1", "用一句话解释什么是 GQA。"),
    ("q2", "解释注意力机制为什么比循环网络更适合长序列，尽量详细。"),
]

# apply_chat_template already inserts the special tokens, so do not add them again.
texts = [
    tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=True,
    )
    for _, prompt in requests
]
inputs = tokenizer(
    texts, return_tensors="pt", padding=True, add_special_tokens=False
).to(model.device)

with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=256,
        do_sample=True,
        temperature=0.9,
        top_p=0.95,
        pad_token_id=tokenizer.pad_token_id,
    )

# Slice by the padded input width; shorter rows were left-padded to this width.
prompt_len = inputs["input_ids"].shape[-1]
for (request_id, _), row in zip(requests, outputs[:, prompt_len:]):
    print(request_id, tokenizer.decode(row, skip_special_tokens=True))
```

- `padding_side = "left"` keeps the last prompt token in the same column for every row; right padding would shift the generated positions.
- `add_special_tokens=False` avoids duplicating BOS / chat-template tokens that `apply_chat_template` already produced.
- `attention_mask` from the tokenizer tells the model which positions are padding; do not drop it.
- `outputs[:, prompt_len:]` removes the padded prompt from every row, so the loop still returns one result per `request_id` in the original order.
- Batching increases peak memory roughly linearly with batch size; start with two rows when memory is tight.
