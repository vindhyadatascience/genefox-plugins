---
name: pos-method-depth-pca
tags: [positive, method-choice, M06]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

Inspect sample structure in GSE999999902, an integer count matrix with a more than100-fold library-size range and libraries flagged below10% of the median. Use a depth-normalized PCA with those flagged libraries excluded, and assess whether depth still drives PC1.
