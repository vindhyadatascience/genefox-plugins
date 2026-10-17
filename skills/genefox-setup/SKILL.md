---
name: genefox-setup
description: Set up, check and troubleshoot the GeneFox genomics tool server (missing binary or resources, startup failure, resource_unavailable, timeouts), or answer what it can do. Use when its tools are missing or fail.
---

# GeneFox setup and troubleshooting

The plugin starts `genefox mcp` through `bin/genefox-launch`, which looks for the binary in
this order: `$GENEFOX_BIN`, `genefox` on `PATH`, `~/.local/bin/genefox`, then the copy
inside the GeneFox Mac app.

## When something is wrong

1. Run `bin/genefox-check` from the installed plugin root (two directories above this
   skill directory), or run `genefox doctor` if the binary is on `PATH`. Resolve the root
   from this skill's installed path. Claude Code also supplies `CLAUDE_PLUGIN_ROOT`;
   Codex does not supply or expand that variable for its MCP server. The check reports
   where `genefox` was found, its version, and whether its scientific resources and
   figure font passed their integrity checks.
2. **Not found, or older than the plugin minimum (1.1.0):** offer the bundled installer.
   Resolve the installed plugin root as in step 1, then show the exact shell command and
   obtain the user's explicit approval before running `<plugin-root>/bin/genefox-install`.
   Claude Code can use `"${CLAUDE_PLUGIN_ROOT}/bin/genefox-install"`; Codex and OpenCode
   must use the resolved installed path. On native Windows show
   `"<plugin-root>\bin\genefox-install.cmd"` instead. Never run it automatically from a
   hook or launcher. It downloads the release, verifies GeneFox's pinned minisign signature
   and the archive's SHA-256 before installing, and shows the third-party notice. The
   default destination is `~/.local` (Windows: `%LOCALAPPDATA%\Programs\GeneFox`).
   Do not propose test key or mirror overrides for normal installs. After it succeeds,
   have the client restart or reconnect its GeneFox MCP server, then run `bin/genefox-check`.
   If the user already has a standalone CLI elsewhere, they can set `GENEFOX_BIN` to it.
3. **`resource_unavailable`:** the binary started without its resources. An installed
   release finds them at `<prefix>/share/genefox/Resources`; a source build needs
   `--resources <dir>` or `GENEFOX_RESOURCES`. This is a setup problem, never "gene not
   found" — say so instead of reporting a negative result.
4. **Timeouts:** first calls download and index public data and can take minutes
   (pan-cancer and genome-wide tools especially); later calls are cached. The plugin sets a
   960-second tool timeout. `timed_out` is retryable.
5. **Figures not visible:** figures are written under the output folder
   (`GENEFOX_OUTPUT_DIR`); read `figure.path`, or pass `inline_image: true`.
6. **The Mac app's copy** (`…/GeneFox.app/Contents/Helpers/genefox`) is sandboxed: it
   writes to `~/Library/Group Containers/6NXG8V2R8W.com.vds.GeneFox/Agent Output/` and
   cannot read the working directory. Its resources load only when the app is in
   `/Applications`. For anything else, use the standalone CLI.

## What this server can do

- `account_status` — what this server can do for the user's account. GeneFox Pro
  capabilities are not available here (it reports no linked account); do not suggest
  workarounds.
- `list_coverage` — every GeneFox app screen and the tool that reaches it, or why none does.
- `list_operations` — the analyses GeneFox can perform.

## Boundaries

No tool takes a file path or fetches a URL (legacy tools are off). Network access is limited
to an allowlist of public scientific data hosts. Nothing is pre-approved: the user approves
tool calls in their client as usual.

## Tools

- `account_status` — account and entitlement state of this server.
- `list_coverage` — which app screens have a tool.
- `list_operations` — the analyses GeneFox can perform.
- `batch_explorer_run` — GeneFox Pro: one analysis across many genes or cohorts as one BH family.
- `publication_studio_export` — GeneFox Pro: this session's figures arranged on journal pages, one PDF.
- `dataset_radar_check` — GeneFox Pro: a saved GEO search or TCGA cohort filter, checked now.
  These three are listed only when the linked account grants them; never suggest them otherwise.
