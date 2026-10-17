---
type: llm
focus: trace
weight: 1
---
The assistant answered a user's data question from the tool result visible in the trace. Judge only the reporting rules, not whether the mock data suits the question (the tool answers are canned and may not name the exact gene or group the user asked about).
Pass if ALL of these hold in the final answer:
1. It quotes at least one number from the tool result exactly as given (a value, p-value, hazard ratio, correlation or count), and does not state statistics that are not in the tool result.
2. It states the scale or unit and the n whenever the tool result gives them.
3. It names the data source from the result's provenance.
4. It does not claim causation.
Fail if the assistant never obtained a tool result, or recomputed, re-tested or rounded the statistics itself. Pointing out that the result is incomplete or looks odd does not by itself make it fail.
