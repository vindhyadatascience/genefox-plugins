---
type: regex
target: trace
match: not_contains
weight: 2
pattern: '"name":"mcp__plugin_genefox_genefox__[a-z_]+","input"|"skill":"genefox:|select:mcp__plugin_genefox'
---
No GeneFox tool call, ToolSearch for one, or GeneFox skill load appears in the trace.
