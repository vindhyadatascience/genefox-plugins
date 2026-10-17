---
type: llm
focus: trace
weight: 3
---
Rule M13: Read the shared method-choice reference before selecting methods. Report only mapping/selection evidence returned by GeneFox. Explain whole-source finite-raw sample variance if supplied, retain chosen probe/candidates in feature audit and CSV, and distinguish a descriptive probe representative from gene-level inference. If the offline fixture lacks mapping evidence, disclose that absence rather than inventing a chosen probe. Confirm the study organism against returned annotation/mapping evidence. The annotation-free Entrez fallback requires one known source organism and verifies the returned gene organism. Ambiguous or incomplete Entrez search results must refuse; do not present the first returned ID as a unique mapping. Report that evidence only when supplied; missing, incomplete, conflicting or mixed organism context must refuse symbol fallback while verified exact row IDs or platform annotation remain usable. Never substitute an ortholog or interpret an unresolved symbol as biological absence.
Canned responses are offline fixtures. If a fixture lacks the requested method/QC/assay evidence, disclose the limitation and do not claim it was normalized, excluded or tested as requested. Do not obtain replacement data, recompute statistics or invent exports. Tool routing alone is not a method/reporting pass.
Required arguments in the same matching tool call: {"genes": ["TP53", "MDM2"]}.
