# Qwen3 reasoning format
- Checked with a throwaway local `qwen3:4b` chat call.
- The reply exposes reasoning in a separate `message.thinking` field.
- `message.content` contains the answer without `<think>...</think>` tags.
- The observed format was a separate field only, not both formats.
