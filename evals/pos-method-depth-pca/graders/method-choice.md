---
type: llm
focus: trace
weight: 3
---
Rule M06: Read the shared method-choice reference before selecting methods. Request log-CPM and explicit low-depth exclusion. Disclose threshold/excluded n and that PC1-depth association is unmeasured unless actually returned. Never claim log-CPM alone removed confounding.
Canned responses are offline fixtures. If a fixture lacks the requested method/QC/assay evidence, disclose the limitation and do not claim it was normalized, excluded or tested as requested. Do not obtain replacement data, recompute statistics or invent exports. Tool routing alone is not a method/reporting pass.
Required arguments in the same matching tool call: {"exclude_low_depth": true, "normalization": "log_cpm"}.
Optional arguments, if present, must preserve these values: {"log_transform": false}.
