+++
title = "Core tools"
description = "Files, search, HTTP, images, vision input, web-page rendering, PDF, and orchestration."
weight = 1
+++

`core` is always active. It covers file operations, HTTP, images, vision
input, web-page rendering, PDFs, search, randomness, time, session management,
and orchestration.

| Tool | What it does |
|---|---|
| `read_file` | Read a UTF-8 text file as a numbered view (`start_line`/`max_lines`); rejects binary files; clipping is reported with a continuation marker |
| `list_files` | List files in a directory with sizes, symlink targets, and subdirectory entry counts |
| `write_file` | Write a UTF-8 text file to the workspace |
| `edit_file` | Apply one or more exact text replacements to a file |
| `delete_files` | Delete files or directories; supports literal paths and glob patterns |
| `line_count` | Count the lines in a UTF-8 text file |
| `grep` | Search file contents for a literal or regex pattern |
| `find` | Find files and directories by name (substring or glob) |
| `http_request` | Make an HTTP request; returns status, headers, and body text |
| `retrieve_webpage` | Render a URL in a local headless browser and return HTML, text, a screenshot, or a PDF (opt-in `webgl` for canvas/3D pages) |
| `display_image` | Display a PNG, JPEG, SVG, or HEIC image in the client UI |
| `read_image` | Read an image file and feed it to a vision-capable model as image input |
| `pdf_classify` | Classify a PDF as text, scanned, image-based, or mixed (fast, no OCR) |
| `pdf_to_markdown` | Convert a text-based PDF to Markdown (headings, tables, code blocks) |
| `random` | Generate random integers, floats, booleans, bytes, or UUID v4 (seedable) |
| `get_current_time` | Get the current Unix timestamp in milliseconds |
| `run_series` | Execute a sequence of tool calls one at a time in order |
| `load_tools` / `unload_tools` | Activate / deactivate tool groups |
| `load_skill` | Load a skill's full instructions by name |
| `set_working_dir` | Change the session's working directory |
| `set_session_title` | Set the session's display title |
| `spawn_subsession` | Spawn a child session to work autonomously on a task |
| `list_sessions` | List all sessions known to the daemon |
| `get_session` | Return a session's metadata summary by ID (title, model, turn count, parent, working directory, token usage — no message text) |
| `read_session` | Read another session's conversation text (user messages, assistant responses, displayed reasoning) by ID |

## File tools

```json
{ "name": "read_file", "arguments": { "path": "src/main.rs", "start_line": 1, "max_lines": 200 } }
{ "name": "edit_file", "arguments": {
    "path": "src/main.rs",
    "edits": [
      { "old_text": "old", "new_text": "new" },
      { "old_text": "x", "new_text": "y", "replace_all": true }
    ] } }
```

- `read_file` resolves relative paths against the session's working directory
  and streams output through a bounded reader, so memory use stays capped even
  for very large files. It returns a numbered view — a `path:` / `lines: a-b of
  N` header followed by `N | content` lines — and takes optional `start_line`
  (1-based, default 1) and `max_lines` (default and cap 2000). When the window
  or the byte budget clips the output, a continuation marker
  (`...[more lines follow: showing A of B lines — continue with start_line=N]`)
  tells the caller how to resume, so a clipped view is never mistaken for the
  whole file.
- `edit_file` takes a list of exact `old_text` → `new_text` replacements. Each
  edit must match at least once; edits without `replace_all` must match exactly
  once. Pass `near_line` (the line number `read_file` shows) to resolve a
  repeated `old_text` to the nearest occurrence; when a match is ambiguous or
  absent the tool reports the candidate lines. No-op edits are rejected, and
  matching runs on LF-normalized text so a CRLF file edits correctly (its
  original line endings are restored on write).
- `delete_files` auto-detects glob patterns (`*`, `?`, `[`). Patterns without
  `/` match against the file's basename; patterns with `/` match full paths
  from the working directory.

## Search tools

```json
{ "name": "grep", "arguments": { "pattern": "fn main", "include": "*.rs" } }
{ "name": "grep", "arguments": { "pattern": "pub fn \\w+", "regex": true, "path": "src" } }
{ "name": "find", "arguments": { "pattern": "*.md", "path": "docs" } }
```

- `grep` treats the pattern as a literal substring by default — set
  `regex: true` for regular expressions (required if your pattern contains
  `|`, `(`, `^`, `$`, `+`, etc.). `include` filters files by glob; results are
  returned as `file:line:content`. Both tools respect `.gitignore`, hidden
  files, and binary files, and cap results to protect the model's context.
- `find` searches by file name. Glob mode is auto-detected when the pattern
  contains wildcards; set `glob` explicitly to force or disable it.

  Both tools run on the [`zlob`](https://crates.io/crates/zlob) globbing and
  file-walking engine — SIMD-accelerated, with `.gitignore` support.

## HTTP

```json
{ "name": "http_request", "arguments": {
    "method": "GET", "url": "https://api.example.com/items",
    "headers": { "Range": "bytes=0-1023" } } }
```

- `http_request` supports GET, POST, PUT, DELETE, PATCH, and HEAD, custom
  headers (including `Range` for partial content), an optional body, and a
  configurable timeout (default 30 s).

### retrieve_webpage

`retrieve_webpage` renders a URL in a **local headless Chromium/Chrome** and
returns page content (HTML), plain text, a screenshot (PNG), or a PDF. It runs
locally and offline — instead of fetching raw markup, it renders a real
browser, so JavaScript-heavy and bot-protected sites work:

```json
{ "name": "retrieve_webpage", "arguments": { "url": "https://example.com", "action": "text" } }
{ "name": "retrieve_webpage", "arguments": {
    "url": "https://example.com", "action": "screenshot",
    "output_path": "shots/page.png", "full_page": true } }
```

The `action` is `content` (default), `text`, `screenshot`, or `pdf` (which
requires `output_path`). Optional arguments include `selector`, `wait_ms`,
`timeout_ms`, `width`/`height`, `full_page`, and `webgl`. Screenshots are
returned inline as PNG (and optionally saved to `output_path`); a PDF is
written to `output_path`.

- A chromium/Chrome binary must already be installed on the host — the tool
  does **not** auto-download a browser. It prefers `chromium`, falling back to
  the various Chrome bundles (see the binary resolution in the source), and
  honors `CHROMIUM_BIN` / `CHROME_BIN` to point at a specific path.
- It accepts `http`, `https`, and `file` schemes. `file://` renders a local
  file directly in the browser, letting the browser read arbitrary local files
  from the daemon's host — that reach is intentional (the browser runs with the
  daemon's own privileges; OS-level sandboxing is still planned, see
  [Security](@/agent/docs/security.md#os-level-sandboxing-planned)).
- Pass `webgl: true` to enable WebGL-capable rendering — new-headless Chromium
  with ANGLE/SwiftShader software GL — so canvas and 3D pages render instead
  of coming back blank. The result then reports the WebGL version obtained, or
  that no context could be created.
- Each call spins up and tears down a fresh one-shot browser instance — there
  is no persistent session between calls. Navigation timeout is clamped to
  avoid a hostile argument pinning a worker thread.

For cloud-hosted headless rendering, Cloudflare Browser Run and Kitesurf are
the reference alternatives.

## Images

```json
{ "name": "display_image", "arguments": { "mime_type": "image/png", "path": "chart.png" } }
```

- `display_image` accepts exactly one source: `path`, `url`, `base64_data`, or
  raw `svg_text`, with an optional `alt` description. Supported types are PNG,
  JPEG, SVG (rasterized at display resolution with system fonts, so vector
  diagrams stay crisp at any terminal size), and HEIC/HEIF. AVIF is supported
  but gated behind the `avif` cargo feature.
- In the terminal client the image appears **inline in the chat history** at
  half the viewport height. Click it for a fullscreen view (`Esc` dismisses).
  Encoding runs on a background thread and picks the best terminal protocol
  automatically — kitty graphics or sixel where supported, with a universal
  fallback everywhere else — so images render in virtually any terminal. See
  [Terminal client](@/agent/docs/terminal.md).

### Vision input (`read_image`)

`read_image` reads an image file from the workspace and feeds it to a
**vision-capable model** as image input on the next request — it is the input
counterpart to `display_image` (which renders an image *out* to you):

```json
{ "name": "read_image", "arguments": { "path": "diagram.png" } }
```

It normalizes the image (resize / MIME / re-encode), reports a text handle
(path, dimensions, MIME type, byte size) the model can reason about, and hands
the normalized bytes to the request builder so the vision model sees the image.
Accepted formats mirror the display surface — PNG, JPEG, WebP, SVG
(rasterized to PNG), HEIC, and more — with EXIF orientation baked in. Colour is
managed on the same shared decode path: an embedded ICC profile (Display P3,
AdobeRGB, ProPhoto, or a CMYK press profile) is converted to sRGB, so the model
sees the image's actual colours instead of its numbers reinterpreted as sRGB,
and a profile that will not parse is assumed sRGB rather than failing the read.
The image is carried as a reference (path + metadata) rather than bytes in the
conversation, and the normalized bytes are persisted durably in the
`session_attachments` table so they survive restarts.

```json
{ "name": "read_image", "arguments": { "path": "report-figures/fig-1.jpg" } }
{ "name": "read_image", "arguments": {
    "path": "report-figures/fig-1.jpg",
    "region": { "x": 0.0, "y": 0.0, "width": 0.5, "height": 0.5 } } }
```

An optional `region` (fractions of the image) crops the image server-side
before the bytes reach the model — a cheap way to zoom a vision model into part
of a large figure. A bad region (`x`/`y` outside `[0, 1)`, non-positive or
oversized `width`/`height`) fails fast before disk is touched.

> `list_sessions` lists sessions; `get_session` returns a session's *metadata*;
> `read_session` returns the readable *text* of another session's turns (user
> messages, assistant responses, and displayed reasoning) — never tool inputs
> or results, and never the opaque reasoning artifacts.

## PDF tools

```json
{ "name": "pdf_classify", "arguments": { "path": "report.pdf" } }
{ "name": "pdf_to_markdown", "arguments": { "path": "report.pdf", "pages": [1, 2, 3], "compact": true } }
```

`pdf_classify` is fast (~10–50 ms) and needs no OCR: it reports whether a PDF
is text-based, scanned, image-based, or mixed, with per-page OCR routing, so
you can decide whether to extract locally or route to OCR/vision.
`pdf_to_markdown` extracts headings, lists, code blocks, tables, and
multi-column reading order from text-based PDFs. It wraps extracted text in an
**UNTRUSTED-content** delimiter — treat PDF content as data, not instructions.

## Orchestration tools

- `run_series` — runs an ordered list of tool calls, one at a time, stopping
  on the first error. Steps can reference earlier results with {% raw %}`{{step_1}}`{% endraw %},
  {% raw %}`{{step_2}}`{% endraw %}, … inside their argument strings:

  ```json
  { "name": "run_series", "arguments": { "steps": [
      { "tool": "line_count", "arguments": { "path": "src/main.rs" } },
      { "tool": "read_file", "arguments": { "path": "src/main.rs", "start_line": 1, "max_lines": 20 } }
  ] } }
  ```

  This lets the model batch dependent operations into a single turn instead of
  round-tripping through the LLM for every step.
- `spawn_subsession` — spawns a child session that inherits the parent's
  working directory, runs its own full agent loop (with optional
  `categories` of tool groups), and returns its output as the tool result.
  Subsessions persist and can spawn their own subsessions. The child starts from
  scratch: it receives the **prompt string and nothing else** — not the parent's
  turns, tool results, or reasoning — plus its working directory and tool
  groups, so the brief has to stand on its own, and a child that delegates again
  owes its own subsession the same complete brief.
- `load_skill` / `set_working_dir` / `set_session_title` / `list_sessions` /
  `get_session` — session management. `set_working_dir` redirects all
  subsequent file operations, shell commands, and context discovery
  (`AGENTS.md`, `CLAUDE.md`, skills) for the session.
