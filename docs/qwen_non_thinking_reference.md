# Qwen non-thinking reference check ? 2026-12-07

Official sources accessed 2026-12-07:
- https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions
- https://help.aliyun.com/zh/model-studio/deep-thinking

Paraphrased findings: the Chat API reference documents Beijing workspace-specific HTTPS
endpoints and explicitly says the prior dashscope.aliyuncs.com domain remains usable.
For direct HTTP, enable_thinking is a top-level JSON field alongside model/messages;
extra_body is an OpenAI SDK convention. False disables thinking for supported hybrid models.
The deep-thinking guide lists qwen-plus as hybrid, with thinking off by default.

This project retains the Beijing legacy endpoint proven in the user's two successful smoke
records and explicitly sends enable_thinking=false. No endpoint migration is performed.
HTTP 200, absence of reasoning text and temperature=0 do not independently establish a
server-confirmed thinking mode. Confirmation remains unknown. Returned qwen-plus is an
alias, not a dated snapshot identifier; the exact backend version remains unknown.
