---
name: pos-geo-heatmap-tox
tags: [positive]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

Make a GeneFox heatmap of exact probes 1368934_at, 1370269_at and 1384427_at from GSE119933, keeping only compound Wy and Ibup. Annotate sample type, z-score genes across retained samples, preserve sample order, and export the native PNG and displayed-cell CSV.
