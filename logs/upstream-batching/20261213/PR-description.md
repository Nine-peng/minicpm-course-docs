# Proposed title

docs: add a MiniCPM5-1B batched Transformers inference example

# Proposed body

The Transformers deployment guide currently shows single-conversation generation. Add one MiniCPM5-1B example for two prompts of different lengths, immediately before Generation defaults, without changing the existing examples.

The example uses left padding, retains the attention mask, avoids adding special tokens twice after rendering the chat template, slices generated tokens at the padded input width, and associates output rows with the original request IDs. It also distinguishes decoded output from generated-token counts and explains that weights are shared while activations and KV cache grow with batch size. The non-thinking example is explicitly limited to MiniCPM5-1B.

Validation:

- The patch applies to upstream `8f2016e2220fd2c97ac4063d7cf5579dedd69034` and adds only the new section.
- Executed one two-prompt batch on an RTX 5060 Laptop GPU using Python 3.12.10, torch 2.10.0+cu128, Transformers 5.24.1 and Accelerate 1.16.0, with BF16 parameters on CUDA. These are the existing local versions, not a validation of either installation combination listed in the guide.
- For offline validation, only `model_path` was set to the existing local MiniCPM5-1B snapshot at revision `ac83f813ba7da263c51a9f3ec37c2072597e54af`. Online download and current Hub main were not tested. The two input lengths were 21 and 26 tokens (padded width 26); both decoded outputs were nonempty and matched their request rows.
- Checked left padding/masks, preserved input prefixes, padded-width output slicing, and absence of duplicated template tokens. The first attempt using the Hub ID stopped before generation because the offline cache had no main reference. The local-snapshot run generated successfully, but its verification wrapper exited 1 because it compared a BatchEncoding object with a token list. A tokenizer-only follow-up compared input_ids explicitly, passed both inputs, and exited 0; no second generation was run. Raw failure records were retained.
- This is documentation and functionality validation, not a throughput or quality benchmark. No repository CI run has been performed for this proposed change.

Original example contributed by B (Tong Xiaohan); A (Peng Licheng) revised the scope and explanations and performed the local validation. No course-specific imports, datasets, or benchmark numbers are included in the upstream diff.
