---
name: pos-method-volcano-cap
tags: [positive, method-choice, M11]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

Make a TCGA-BRCA tumor-versus-normal volcano plot for a gene panel. If extremely small q-values are capped on the plot, explain the display cap and preserve the original values in the exported table.
