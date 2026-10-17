---
name: pos-cbioportal-mutsig-brca
tags: [positive]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]
---

List the published MutSig significantly mutated genes for public cBioPortal study brca_tcga. Keep the exact provider p/q values and make one shareable report in PDF and HTML with all records. Disclose unavailable method metadata.
