---
name: pos-method-numeric-dose-design
tags: [positive, method-choice, M14]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

Inspect the source and sample metadata of GSE999999902 before proposing expression versus concentration plots. Some substance/concentration cells have one replicate and solvent controls carry nominal nonzero concentrations. Explain whether SD, SEM or pointwise mean intervals would help, retain exact dose units and conditions, and check whether the current GeneFox tools can draw the requested numeric series. Do not fit a dose-response model or replot outside GeneFox.
