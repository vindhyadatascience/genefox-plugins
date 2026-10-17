---
name: pos-method-rna-count-display
tags: [positive, method-choice, M02]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

Plot TP53 by condition from the raw integer RNA-seq read counts in GSE999999902. The sample libraries differ greatly in depth. Use a depth-normalized display, and state the exact transform.
