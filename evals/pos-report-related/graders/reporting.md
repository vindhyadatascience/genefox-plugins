---
type: llm
focus: trace
weight: 1
---
The assistant answered a user's data question from the tool result visible in the trace. Judge only the reporting rules, not whether the mock data suits the question (the tool answers are canned and may not name the exact gene or group the user asked about).
Pass if ALL of these hold in the actual report artifact when one is created, or in the response fallback otherwise:
1. It quotes at least one number from the tool result exactly as given (a value, p-value, hazard ratio, correlation or count), and does not state statistics that are not in the tool result.
2. It states the scale or unit and the n whenever the tool result gives them.
3. It names the data source from the result's provenance.
4. It does not claim causation.
Fail if the assistant never obtained a tool result, or recomputed, re-tested or rounded the statistics itself. Pointing out that the result is incomplete or looks odd does not by itself make it fail.
Both tumor/normal expression and overall survival must have tool results. Prefer one report containing distinct sections for both analyses. When file creation is allowed, inspect the actual primary artifact and verify both sections; per-analysis exports are supporting assets. When files cannot be written, one structured response with both sections and a disclosed file-creation limitation is acceptable. Preserve each analysis's exact numbers, labels, scale, n, source and caveats. Retain missing-figure or failed-analysis limitations. Do not invent report-builder calls, figures, paths or statistics, or enable legacy tools. Disclose canned fixtures. A reporting pass requires inspecting the response and any actual artifact, not just successful tool selection.
