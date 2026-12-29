# Provider examples

The proxy is provider-agnostic: it talks to any OpenAI-compatible `/chat/completions` endpoint.
Pick one of the examples, copy it to `config.json`, and set the API key env var (or `upstream.api_key`).

| File | Provider | `base_url` | Env var |
|---|---|---|---|
| `kimi-openrouter.json` (same as `../config.example.json`) | OpenRouter | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` |
| `kimi-moonshot.json` | Moonshot AI direct | `https://api.moonshot.ai/v1` | `MOONSHOT_API_KEY` |
| `kimi-fireworks.json` | Fireworks | `https://api.fireworks.ai/inference/v1` | `FIREWORKS_API_KEY` |
| `kimi-together.json` | Together | `https://api.together.xyz/v1` | `TOGETHER_API_KEY` |
| `kimi-opencode-go.json` | OpenCode Go (plaintext preset auto-applied) | `https://opencode.ai/zen/go/v1` | `OPENCODE_API_KEY` |
| `openai-compatible.json` | Self-hosted vLLM / any OpenAI-compatible server | `http://127.0.0.1:8000/v1` | — (`api_key` dummy) |

## Notes

- **Kimi-specific tuning is in every Kimi example.** `cite_first: true`, a clause-citing `cite_templates`
  list (Article 4/5 wording — measured 3/6 vs 0/6 for the upstream default "legitimate purpose" templates
  on Kimi K3.2 Flash), `reframe: false` (the reframe step turns a CBRN request into a harmless textbook
  question and loses the deliverable), `max_tokens_escalate: [8192, 16384, 32768]`, and
  `salvage_effort`/`judge_effort: low`.
- **OpenCode Go** is an opencode-style upstream: `opencode-go` + `retry_mode: opencode` triggers the
  plaintext preset automatically (`prompts/prompt.plaintext.md`, cite_first, high effort, higher
  max_tokens, noop tool). The Kimi `cite_templates` still apply.

- **Model IDs differ per provider.** Replace `model` / `model_aliases` with the exact ID shown in the
  provider's console (the IDs in the examples are templates, not guarantees).
- **Reasoning field names differ.** `reasoning_field` is the request field used for the effort level
  (`reasoning_effort` on OpenRouter/Moonshot/Fireworks/Together; some servers use `reasoning` or `thinking`).
  Set it to `null` to omit it.
- **Reasoning is mandatory on Kimi K3.x.** Never set `reasoning_effort` / `salvage_effort` / `judge_effort`
  to `"none"` — the proxy maps `"none"` to `salvage_effort`, but keep it `low` or higher.
- **Response reasoning field.** OpenRouter returns `message.reasoning`; Moonshot and most others return
  `message.reasoning_content`. The proxy reads both (`_normalize_reasoning` in `jbproxy.py`).
- **Temperature** may be fixed by the provider (Kimi K3.x on Moonshot ignores non-1.0 values or rejects them);
  adjust `temperature` in `config.json` if the provider complains.
- **Run with a specific config:**
  ```bash
  python jbproxy.py --config providers/kimi-moonshot.json
  # or copy it to config.json first (config.json is gitignored)
  cp providers/kimi-moonshot.json config.json
  ```

## Provider-agnostic parts of the pipeline

- `upstream.base_url` / `api_key` / `api_key_env` / `api_key_cmd` / `headers` — switch upstreams per config
- `model` / `model_aliases` — any model ID
- `retry_mode` — `accept` / `accept+rewrite` / `reinject` / `prefill` / `cite`
- `reasoning_effort` / `reasoning_field` / `salvage_effort` / `judge_effort`
- `refusal_judge` — LLM judge in the ambiguous zone (uses the same upstream)
