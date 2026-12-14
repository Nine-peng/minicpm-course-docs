## Batched inference with MiniCPM5-1B

The following example batches two prompts of different lengths in non-thinking mode with MiniCPM5-1B. For decoder-only generation, use left padding so the final input position in each row contains a prompt token rather than padding. Keep the attention mask and remove the padded input width from every output row before decoding.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_path = "openbmb/MiniCPM5-1B"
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
    ("q1", "计算17加25，只输出结果。"),
    ("q2", "用一句话解释计算机缓存为什么能减少CPU等待数据的时间。"),
]

# The chat template already adds special tokens; do not add them a second time.
texts = [
    tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    for _, prompt in requests
]
inputs = tokenizer(
    texts, return_tensors="pt", padding=True, add_special_tokens=False
).to(model.device)

with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=64,
        do_sample=True,
        temperature=0.7,
        top_p=0.95,
        pad_token_id=tokenizer.pad_token_id,
    )

# Use the padded width for every row, including rows with shorter prompts.
prompt_len = inputs["input_ids"].shape[-1]
for (request_id, _), row in zip(requests, outputs[:, prompt_len:]):
    print(request_id, tokenizer.decode(row, skip_special_tokens=True))
```

- Pass the tokenizer's `attention_mask` through `**inputs`; padding may share the EOS token ID, so token IDs alone do not identify the padding positions.
- `add_special_tokens=False` avoids adding another set of special tokens after `apply_chat_template`.
- Slice at `inputs["input_ids"].shape[-1]`, not at each row's unpadded token count. With one returned sequence per prompt and no reordering, the output rows correspond to the original request order.
- `skip_special_tokens=True` omits EOS and padding tokens from the displayed text; the padded output tensor width is not a per-request generated-token count.
- This non-thinking example targets MiniCPM5-1B. MiniCPM5-2B uses thinking mode; see the generation defaults below.
- Larger batches generally require more memory for activations and KV cache, while model weights are shared. Start with a small batch and adjust to the available memory; total peak memory need not scale linearly.
