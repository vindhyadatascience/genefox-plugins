---
name: pos-method-geo-multiple-probes
tags: [positive, method-choice, M13]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

Make a GEO heatmap of TP53 and MDM2 in GSE999999919. If a symbol maps to multiple probes, disclose the actual selection rule and chosen row, preserve the exact row mapping in exports, and do not select a probe for a stronger group difference.
