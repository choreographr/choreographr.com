+++
title = "Accounts & providers"
description = "Configuring model accounts, API keys, and the 200+ provider catalog."
weight = 4
+++

## Accounts

Accounts can be managed either in the TUI or via `~/.config/choreographr/accounts.toml`.

In the TUI, press `Alt+A` to open the **accounts** page, then `n` to add an
account (choose a provider, name it, and paste its API credential). See the
[quick start](@/agent/docs/quick-start.md) for the full walkthrough.

If you prefer to edit the file directly, accounts are configured via
`~/.config/choreographr/accounts.toml`. Account
names must be lowercase alphanumeric with hyphens or underscores
(`[a-z0-9_-]`). Each session may have its own account, set via
`/account <name>`; there is no global default account.

Switching a session's account is a **staged, atomic choice**. Choosing an
account on the accounts page runs a five-step flow: the daemon reports what the
candidate account offers, the model picker opens on the daemon's suggested
model, that model's reasoning levels are fetched and shown in their own dialog,
and only then is the whole choice — account, model, and reasoning effort —
written in a single `SetSessionChoice` call. `Esc` at any point sends nothing,
so a session can never hold an account without a model, a model without an
effort, or an effort the model does not support.

Changing an account outside the flow (editing `accounts.toml`, removing one)
invalidates the cached provider client of every session bound to it and
refreshes the session's recorded provider slug, so slug-keyed facts such as the
context window and reasoning capability stay exact instead of going stale until
the next request.

`accounts.toml` is watched and **reloads automatically** when edited
externally: the daemon re-reads, applies the change, drops cached providers for
accounts that disappeared and rebuilds them for ones whose config changed, and
pushes the fresh list to connected clients. The daemon's own `/add-key` writes
are detected and ignored as no-ops.

```toml
[[account]]
name = "main"
provider = "openai"
prompt_cache_affinity = true   # force the per-session cache-affinity body field on/off

[[account]]
name = "chatgpt"
provider = "chatgpt"          # OAuth provider: create it, then `/login chatgpt`

[[account]]
name = "claude"
provider = "anthropic"
meter = "payg"                 # billing meter for the warm gate: payg|tokens|requests|flat|unknown
cache_warming = "streaming"    # override the global [cache_warming] mode

[[account]]
name = "gemini"
provider = "google"

[[account]]
name = "local"
provider = "ollama"
base_url = "http://localhost:11434/v1"
streaming = false
retry_max_attempts = 3
```

## Credentials: API keys and OAuth

Keys can be managed in the TUI — on the accounts page (`Alt+A`), select an
account and press `c` to enter its API credential.

Alternatively, add a key for the service the account uses with the slash
command:

```
/add-key openai sk-...
```

The credential travels to the daemon as a **typed value** (API key, X tokens, or
OAuth grant) over the local socket or the Noise-encrypted TCP connection — no
key material rides the add path — and the daemon encrypts it to its own binding
public key before it reaches disk. The daemon starts **locked**, so an add is
refused until you `/unlock`; `/lock` clears credentials from memory again.
Sessions can be created and browsed while the daemon is locked — credentials are
only required when running prompts.

### OAuth sign-in

Some providers authenticate with an account sign-in instead of an API key. When
a provider's catalog entry carries an OAuth profile, the account takes no key:
create it, then sign in.

```
/login chatgpt
```

`/login <account>` (alias `/add-oauth`) opens the provider's consent screen
through a loopback callback. On a remote or SSH host, pass `--device` for the
headless device-code flow. What gets stored is the durable **grant** — refresh
token, client registration, and identity claim — encrypted in the keystore like
any other credential; the short-lived access token lives in daemon memory only
and is refreshed and rotated for you, proactively before it expires and once on
a `401`. If the provider rejects the grant outright, the session says so and
asks you to sign in again instead of failing silently.

An account holds **one** credential, so signing in replaces an existing key for
that account — and adding a key replaces an OAuth grant.

A provider the bundled catalog does not know can be given an OAuth profile in
the [user overlay](#catalog-overlays) with a `[provider.<slug>.oauth]` table
(`issuer`, `authorize_path`, `token_path`, `scopes`, `redirect_ports`,
`code_exchange_encoding`, `refresh_encoding`, `device_code`, and an optional
public `client_id`). A partial block is warned about and skipped, leaving the
provider's API-key behaviour in place.

## Providers

Choreographr supports **200+ providers** — 208 in the bundled catalog — across
three wire protocols:

- **OpenAI-compatible** — OpenAI, DeepSeek, Mistral, xAI Grok, Groq, Together
  AI, OpenRouter, Hugging Face, GitHub Models, GitHub Copilot, NVIDIA NIM,
  Cerebras, Fireworks AI, Alibaba (Qwen), Moonshot AI (Kimi), Perplexity, Z.ai,
  Xiaomi MiMo, Qwen Token Plan, OpenCode Zen/Go, Ollama (local/cloud), LM
  Studio, and many regional or niche gateways.
- **Anthropic Messages** — Anthropic Claude, MiniMax, Vercel AI Gateway, Kimi
  Code, and more.
- **Google Generative AI** — Google Gemini.

### Model APIs

Currently Choreographr supports the following model APIs:

- **OpenAI** — Chat Completions (used by almost all model providers) and
  Responses, including
  [programmatic tool calling](https://developers.openai.com/api/docs/guides/tools-programmatic-tool-calling)
  (gpt-5.6+ models)
- **Anthropic**
- **Gemini**

Other major APIs will be supported in future:

- AWS Bedrock Runtime
- Google Vertex AI
- Azure OpenAI (classic)
- AWS SageMaker
- gRPC-based inference servers (Triton, ONNX Runtime, TensorRT-LLM)
- Cohere native API
- AI21 native API
- Ollama native `/api/chat`

The provider/model catalog is built from **[models.dev](https://models.dev)**
plus policy overlays that supply everything models.dev can't express. Adding a
new OpenAI-compatible provider needs no client code. See the [`catalog/`](https://github.com/choreographr/choreographr/tree/master/choreo-ai-protocols/catalog)
directory for the full provider list.

A resold offering can name the models.dev record it is a resale of
(`canonical_model_id`), so a provider whose own entry lists no limits still
reports the underlying model's real **context window** and output ceiling
instead of showing them as unknown. The link is followed one hop and parsed
strictly — never inferred from a matching model string or a stripped prefix,
because a resold offering may carry different limits. Everything a route
decides (protocol, endpoint, auth, max-tokens field, reasoning pass-back,
modality gates) is still matched on the wire id exactly.

### Catalog overlays

The catalog is assembled in three layers, lowest precedence to highest:

1. **models.dev base** — the provider/model information. In
   `choreo-ai-protocols/catalog/`, a **models.dev snapshot** (`models.dev.json`,
   a local, gitignored file that `catalog-gen` fetches from models.dev when
   absent) is normalized into the embedded postcard blob `catalog.bin` — the
   only committed catalog data file. `catalog.bin` is compiled into the binary
   as the built-in fallback, while the daemon keeps a **live** copy regenerated
   from models.dev at runtime (cached on disk and re-fetched when stale; the
   embedded snapshot is used when no live copy is available). It carries the
   provider/model facts: context windows, output limits, reasoning support and
   levels, the Responses-API flag, per-model token prices, vision/image
   modalities, temperature, and deprecation.
2. **Built-in overlay** — [`catalog/models-overlay.toml`](https://github.com/choreographr/choreographr/blob/master/choreo-ai-protocols/catalog/models-overlay.toml),
   compiled into the binary and merged at load time. It carries everything
   models.dev can't express: wire-protocol selection, endpoint policy, per-model
   passback exceptions (e.g. Anthropic `tool_loop` pins, Responses-API flags),
   the prompt-cache TTL policy (`prompt_cache_short`/`prompt_cache_long`), the
   per-session cache-affinity dialect (`cache_affinity`), the per-model
   extended-retention spelling (`cache_retention`), request-body compression
   (`request_compression = "gzip"`/`"zstd"`, opt-in since the server must
   decompress), and the local/niche providers models.dev doesn't cover
   (`ollama`, `kimi-code`, `custom-*`, …) defined wholesale with their full
   model lists.
3. **User overlay** — `~/.config/choreographr/models-overlay.toml`, optional and
   sharing the same schema, merged last so it wins. Use it to fix or extend the
   catalog without rebuilding. It is **watched live** alongside `accounts.toml`,
   and deleting it falls back to the two built-in layers; see
   [Runtime refresh](#runtime-refresh).

#### Runtime refresh

At startup the daemon loads the base from the cache at
`$XDG_DATA_HOME/choreographr/catalog.bin` (falling back to the embedded blob)
and revalidates it against models.dev with an etag conditional GET on a
background thread (304 keeps the cache; 200 normalizes, swaps, and persists it).
Refresh pacing is a **25 h attempt cooldown**: at most one fetch per 25 h
regardless of the last outcome (200, 304, or failure), anchored on a wall-clock
attempt timestamp persisted in the daemon DB (`catalog_state`) and recorded
before each fetch — so the cadence survives restarts, a crash mid-fetch cannot
re-trigger an immediate re-fetch, and each daemon's fetch time drifts +1 h/day
to spread load across the daily cycle. The startup fetch is gated: it runs
immediately only when there is no valid cache, no recorded attempt, or the
attempt is stale; otherwise the daemon skips the network hit and arms the
revalidation timer for the remaining time. `/refresh-models` bypasses the
cooldown at any time. The models.dev etag also lives in the DB and is written
only after the cache bin is on disk (crash-safe ordering; a missing cache never
sends `If-None-Match`).

The user overlay is watched through a shared config-file watcher (together with
`accounts.toml` and the ACL file) and reloads automatically on change; deleting
it falls back to the built-in layers, and the config dir is created at startup so
the watch installs even on a fresh system. `/refresh-models [--force]` re-fetches
the upstream catalog on demand and re-reads the user overlay; a burst of requests
is coalesced into one fetch, while each requester's status reflects its own
`--force` flag.

An overlay is a TOML file: add a `[provider.<slug>]` table for each provider you
want to change, and a `[provider.<slug>.models."<model-id>"]` sub-table for each
model. Create and edit `models-overlay.toml` freely; any key not listed below is
ignored with a warning.

#### Overlay schema

Provider scalar keys (`[provider.<slug>]`), all optional:

| Key | Type | Meaning |
|---|---|---|
| `protocol` | string | Wire protocol: `"openai"`, `"anthropic"`, or `"google"` |
| `max_tokens_field` | string | OpenAI protocol only: `"max_completion_tokens"` (default) or `"max_tokens"` |
| `base_url` | string | API base URL |
| `default_model` | string | Model used when no account/session model is set |
| `display_name` | string | Human-readable name (only needed for providers not in the base) |
| `prompt_cache_short` | integer | Prompt-cache TTL of the default ephemeral tier, in seconds |
| `prompt_cache_long` | integer | Prompt-cache TTL of the extended tier, in seconds |
| `request_compression` | string | `"gzip"`, `"zstd"`, or `"identity"` (default) — compress request bodies for endpoints that decode them. Opt-in: the server must decompress, so leave it off unless support is known. A provider that rejects the encoding with `415` is downgraded to identity for the process |
| `cache_affinity` | string | `"off"` (default), `"prompt-cache-key"`, or `"openrouter-session"` — which per-session cache-affinity field this provider accepts. The daemon fills it with the turn's **real session id**, never a constant |
| `responses_stateless` | boolean | `true` when this provider's Responses endpoint is the *stateless* dialect (the ChatGPT/Codex backend): the system prompt rides the top-level `instructions` field instead of a `system` input item, `store` is off, nothing chains via `previous_response_id`, and the full history is sent on every request. A property of the **backend**, not of a model id — pair it with a reasoning passback of `all_turns` on every model. Default `false` (the standard chaining shape) |

Per-model keys (`[provider.<slug>.models."<model-id>"]`), all optional:

| Key | Type | Meaning |
|---|---|---|
| `context_window` | integer | Context window in tokens (`0` = unknown) |
| `canonical_model_id` | string | The models.dev identity this offering is a resale of, as `provider/model` (e.g. `openai/gpt-5.6-luna`). Used **only** to borrow portable facts — the context window and output ceiling — that the offering does not record itself; an exact value on the offering always wins. Followed at most one hop, never inferred from a similar model string, and never consulted for anything a route decides (protocol, endpoint, auth, reasoning, modality), which stays exact-match on `model` |
| `max_output_tokens` | integer | Output-token ceiling (`0` = unknown) |
| `reasoning_supported` | boolean | Whether the model does reasoning |
| `reasoning_levels` | array of strings | Reasoning-effort slugs (e.g. `["off", "low", "high"]`) |
| `responses` | boolean | Whether the model uses the OpenAI Responses API |
| `reasoning_passback` | string | How reasoning is echoed between turns: `"none"`, `"tool_loop"`, `"all_turns"`, `"signature"`, or `"response_id"` |
| `reasoning_echo_field` | string | The wire key replayed reasoning is shaped as (e.g. `"reasoning_content"`) |
| `reasoning_echo_required` | boolean | Whether that key must be **present** on every assistant message, empty when there is nothing to echo |
| `reasoning_content_required` | boolean | Legacy alias that sets both halves above (DeepSeek/GLM chat) |
| `supports_vision` | boolean | Whether the model accepts image input |
| `supports_image_output` | boolean | Whether the model generates images |
| `temperature` | boolean | Whether the model accepts a `temperature` parameter |
| `deprecated` | boolean | Lifecycle status |
| `prompt_cache_short` | integer | Per-model override of the default cache TTL, in seconds |
| `prompt_cache_long` | integer | Per-model override of the extended cache TTL, in seconds |
| `cache_retention` | string | `"prompt-cache-retention"` (pre-GPT-5.6 top-level `prompt_cache_retention = "24h"`) or `"prompt-cache-options"` (GPT-5.6+ nested `prompt_cache_options.ttl = "12h"`, Responses API only). **Model-level only** — the spelling depends on the model generation. Emitted only when the model also declares a long TTL tier |

#### Merge semantics

- **Provider scalars** are replaced field-by-field; any key you omit falls
  through to the lower layer.
- **Per-model entries** are keyed by `(provider, model id)`. Naming a model
  replaces only the fields you set onto the existing entry — everything you
  don't mention stays intact — and adds the entry if the model is new.
- **New providers** (a `[provider.<slug>]` table absent from the base) are
  created wholesale: give them `display_name`, `protocol`, `base_url`,
  `default_model`, and their `models`.
- **Unknown keys are warned and skipped**, never fatal, so a typo can't break
  the daemon.

#### Example user overlay

```toml
# Patch policy and catalog information for a provider that already exists.
[provider.deepseek]
max_tokens_field = "max_completion_tokens"
default_model = "deepseek-v4-pro"

[provider.deepseek.models."deepseek-v4-pro"]
context_window = 131072
reasoning_supported = true
reasoning_levels = ["off", "low", "high"]
reasoning_passback = "tool_loop"

# Define a provider models.dev doesn't list (created wholesale).
[provider.my-gateway]
display_name = "My Gateway"
protocol = "openai"
base_url = "https://gateway.example.com/v1"
default_model = "my-model"

[provider.my-gateway.models."my-model"]
context_window = 65536
supports_vision = true
```

### Account overrides

Every field has sensible defaults from the provider catalog and can be
overridden per-account:

| Field | Description |
|---|---|
| `base_url` | API base URL |
| `streaming` | Enable/disable streaming responses |
| `stream_options` | Include usage in stream |
| `retry_max_attempts` | Max retry count on transient errors |
| `retry_initial_backoff_ms` | Initial backoff between retries (ms); must not exceed `retry_max_backoff_ms`. Capped at 3,600,000 ms (1 h) like the max — an over-ceiling value is rejected when the accounts file loads and at `accounts add`, and the library clamps it with a warning for programmatic configs |
| `retry_max_backoff_ms` | Max backoff between retries (ms). This is the `Retry-After` budget: a 429/503 whose `Retry-After` exceeds it fails immediately instead of retrying. Capped at 3,600,000 ms (1 h) — an over-ceiling value is rejected when the accounts file loads and at `accounts add`, and the library clamps it with a one-time warning (per distinct value) for programmatic configs |
| `connect_timeout_secs` | TCP connect timeout |
| `request_timeout_secs` | HTTP request timeout |
| `total_timeout_secs` | Wall-clock deadline for a single request attempt including the streaming body (default 3600 s; 0 disables). Complements `request_timeout_secs` (idle/no-progress): armed before the request is sent and re-armed on each retry, so one attempt's budget spans DNS → connect → headers → body (ureq's `timeout_global` bounds it from DNS through the first body byte, and the SSE consumer enforces the same deadline with an exact timer, so it fires even when keep-alive bytes trickle in). Expiry surfaces as a dedicated `deadline_exceeded` error. Each retry restarts the deadline, so retries + backoff can exceed it in aggregate |
| `model_list_path` | Custom models list endpoint path |
| `responses_path` | Custom responses endpoint path |
| `chat_completions_path` | Custom chat completions endpoint path |
| `default_request_format` | Request format: `"chat_completions"` or `"responses"` |
| `chat_completions_max_tokens` | Default max tokens for chat completions |
| `model_max_tokens` | Per-model max token caps |
| `chat_completions_max_tokens_field` | Token field: `"max_tokens"` or `"max_completion_tokens"` |
| `model_max_tokens_fields` | Per-model token field overrides |
| `responses_max_output_tokens` | Default max output tokens for the Responses API |
| `model_responses_max_output_tokens` | Per-model max output tokens for the Responses API |
| `programmatic_tool_calling` | Enable programmatic tool calling (Responses API, gpt-5.6+) |
| `context_window` | Default context window for all models (overrides catalog defaults) |
| `model_context_windows` | Per-model context window overrides (e.g. `{"gpt-4.1-nano": 1048576}`) |
| `meter` | Billing meter for prompt-cache warming: `payg`, `tokens`, `requests`, `flat`, or `unknown` |
| `cache_warming` | Per-account override of the global `[cache_warming]` mode |
| `prompt_cache_affinity` | Force the per-session cache-affinity body field on or off for this account (omitted = follow the provider catalog's capability). A **stateless Responses** provider (the ChatGPT/Codex dialect) is outside the verified prompt-cache surface and never receives the field, whatever this says |

Every token limit above (`chat_completions_max_tokens`, `model_max_tokens`,
`responses_max_output_tokens`, `model_responses_max_output_tokens`) is clamped
down to the catalog's per-model `max_output_tokens` fact
(`lookup_max_output_tokens`) when the lookup resolves and the request exceeds it;
a lower request is never raised, and unknown models or `0` (unknown) pass through
untouched.

> **Transient gateway 400s.** On the opencode.ai zen/go gateway, a `400` that
> carries the gateway's own message-content rejection (`Message content must
> contain text` / `… supports text content only`) or its opaque model-only stub
> is resent up to two more times: the gateway enforces that content check on only
> some routes, so the identical request bytes can be rejected once and accepted
> on a retry. No other provider's `400` is retried, the extra attempts are
> independent of the per-send budget, and `retry_max_attempts = 1` disables it.

The Responses API is fully supported — including tool use, streaming, reasoning
effort slugs (mapped to the `reasoning_effort` wire field), multi-turn chaining
via `previous_response_id`, and **programmatic tool calling** (gpt-5.6+ models).
With `default_request_format = "responses"`, system messages go into the `input`
array and tool results into `function_call_output` input items. Programmatic tool
calling auto-enables for gpt-5.6 models using the Responses API; set
`programmatic_tool_calling = true` to override.

### The ChatGPT/Codex backend

The `chatgpt` provider (a ChatGPT subscription signed in with `/login`) speaks a
**stateless** Responses dialect that is not the standard API: it rejects a
`system`-role input item, keeps no server-side transcript, and honours no
`previous_response_id`. The request shape follows from that one catalog fact
(`responses_stateless`): the system prompt is hoisted into `instructions`,
every request sends `store: false` with the full conversation rebuilt, and
nothing chains. The hosted `programmatic_tool_calling` tool is withheld (that
backend rejects unknown hosted tools) as is the prompt-cache affinity field.

Reasoning still carries across turns. Because nothing chains, the request asks
for `include: ["reasoning.encrypted_content"]` and every captured reasoning item
— encrypted payload included — is replayed verbatim into `input` ahead of the
assistant message it belongs to, which is what the bundled `all_turns` passback
pin on those models selects.

The curated model list is the **gpt-5.6** family (`gpt-5.6-sol`,
`gpt-5.6-terra`, `gpt-5.6-luna`, defaulting to `gpt-5.6-luna`): a ChatGPT
account refuses older ids. Their context windows are not pinned in the overlay;
they are borrowed from the OpenAI counterparts through `canonical_model_id`.

## Image generation and editing

Both [image tools](@/agent/docs/tools/image.md) resolve their provider from the
session's account:

- `generate_image` — OpenAI-compatible accounts use the OpenAI Images adapter
  (`gpt-image-*`), z.ai / Zhipu accounts use `glm-image`, and fal.ai accounts use
  their hosted image models (with an optional `seed`).
- `edit_image` — OpenAI Images, xAI (`grok-imagine`), and Google Gemini (which
  generates and edits through `generateContent`), plus fal.ai. z.ai / Zhipu is
  generation-only, and Anthropic has no image backend.

The model is chosen from the provider's catalog entries — image-output models
for generation, edit-capable models for editing — and can always be overridden
by passing `model` explicitly.
