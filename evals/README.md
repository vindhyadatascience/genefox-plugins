# Passive plugin evaluation

The original 31 plain questions never name GeneFox: 26 public-genomics questions
and five negative cases (general biology, local Python, and a recipe). Five additional
report-packaging cases cover related analyses, a single analysis, explicitly separate
reports, default PDF/HTML pairs and an HTML-only request, bringing the suite to 36 cases. `make_suite.py`
regenerates the Claude plugin-eval cases and shared canned tool responses.
It preserves `_tools.json` when called without a new captured tool list.

For Codex and OpenCode, `mock-server.py` serves the same responses over stdio MCP.
It performs no analysis, network requests or scientific file writes. The tool
schemas and initialization instructions are captured from the public server
contract. It rejects malformed request shapes and unknown tool names before
opening a fixture, and remains usable after a refused request.

Install the normal plugin first, then run:

```sh
python3 Integrations/agent-plugins/evals/run-codex.py --output /absolute/path/to/codex-results
python3 Integrations/agent-plugins/evals/run-codex.py --host opencode \
  --plugin-root /absolute/path/to/Integrations/agent-plugins \
  --output /absolute/path/to/opencode-results
```

Despite its historical filename, `run-codex.py` measures both hosts. It uses their
existing model and login. Runs are sequential within each host, use a fresh
session per case, and terminate their own process group on timeout. `--case`
selects a case-directory glob; `--timeout` defaults to 240 seconds per case.
The CLI's `GENEFOX_BIN` is overridden only in the evaluation child environment.

Both hosts receive the offline tool limits corresponding to the Claude case
allowlist: skill reads and MCP calls, with no browsing, package installation,
replacement datasets or analysis code. Codex disables web search and browser
and computer tools. OpenCode gets a temporary configuration in the results
folder selecting its own primary evaluation agent with read/skill and mock GeneFox
permissions, explicit denial of every delegation target, and other tools denied.
External OpenCode plugins are disabled for the child with `--pure`; the existing
model and login remain in use. This changes no global permissions or plugin configuration.
The trace is independently checked against read, skill and the captured mock tool names;
any extra tool (including a denied attempt) or malformed JSON event fails policy acceptance. Canned output must
be disclosed and must never be presented as a verified live finding.

Each run writes its settings (including the complete fixture SHA-256), raw traces, stderr, objective selection results,
arguments and exact host-reported usage. Negative cases must neither call a
GeneFox tool nor load a GeneFox skill. The two-gene case also requires
`tcga_expression` with `second_gene=GATA3`. Selection requires a completed turn,
exit 0 and no timeout. OpenCode also records `policy_pass`, `unexpected_tools`,
`trace_errors` and `constrained_pass`. The runner exits successfully only when both
selection and policy pass; a routing pass remains visible when an unexpected tool
invalidates constrained acceptance. Reporting remains separately reviewed using the shared
`graders/reporting.md` criteria; `reporting_reviewed: false` is intentional until
that review occurs. Correct tool selection alone is not a reporting pass.

Codex's input count includes cached input; do not add the cache count again.
OpenCode retains each step's tokens and provider-reported cost without assuming
its accounting matches Codex. Compare hosts and revisions only with matching
questions, fixture versions, limits and model settings. No cheaper-path claim
follows from comparing an unrestricted run with an offline run.

`--unrestricted-baseline` preserves the original Codex measurement mode for
comparison. It may browse or attempt live analysis after recognizing a mock,
so it is not comparable with the constrained offline suite. Keep those traces
separate. The default mode is the offline evaluation.

The current metadata capture includes all 54 tools visible with
`genefox mcp --no-model-tools`, including `geo_finder_plan`. The default MCP
profile exposes 59 tools; this scientific selection fixture excludes
`local_model_status`, `tcga_ask_open`, `geo_ask_open`, `ask_turn` and `ask_close`.
Live metadata and initialization instructions match this model-disabled profile.
The initialization capture is refreshed only from the compiled server when its
production guidance changes; scientific canned results, prompts and graders stay
unchanged. `publicEvaluationCaptureMatchesServer` checks both the initialization
and complete tool-list capture against the compiled profile. Keep older traces
with their original fixture SHA when comparing guidance revisions.
Unicode validation remains server-side;
the query and DE group-label schemas omit provider-incompatible regex patterns.
The original 31 prompts, graders and supplied statistics remain unchanged. The cBioPortal
catalog now supplies fixed offline study identifiers for follow-up calls; missing
identifiers previously caused a correct refusal instead of the expected expression
call. Reporting guidance explicitly forbids derived summaries and guessed label
mappings. Preserve
older traces as measurements of their original fixture version; rerun both hosts
against the same refreshed capture before comparing them.

GeneFox Pro tools (`batch_explorer_run`, `publication_studio_export`, `dataset_radar_check`)
are listed only by a server whose account grants them, so the public capture never contains
them. Their cases live in a separate suite root, `../evals-pro/` (a sibling of this folder, so a
default `claude plugin eval` run, which discovers cases recursively under `evals/`, stays
free-tier only), with its own `evals-pro/mocks/genefox/_tools.json` (the compiled server's Pro listing: what a granted server adds to
the public one) and one canned response per Pro tool. That capture is never hand-edited:
`ProToolGateTests.proEvaluationCaptureMatchesTheGrantedServer` compares it with the compiled
registry under a grant, and writes the current listing to the file named by
`GENEFOX_WRITE_PRO_CAPTURE` to regenerate it; `make_suite.py` then rewrites the Pro mocks and
cases. Run them with `run-codex.py --profile pro`, which serves the public plus Pro tools
(`mock-server.py` with `GENEFOX_EVAL_PROFILE=pro`) and allows the Pro tools for OpenCode. The
public profile, and every public case, are unchanged. With Claude's harness, run
`claude plugin eval <plugin> --eval-dir evals-pro`; it serves only the Pro mocks there, not the
public tools beside them.

For the packaging cases, select `--case 'pos-report-*'`. Review their reporting graders
against the trace; the related, paired and separate cases require both `tcga_tumor_normal` and
`tcga_survival`, although the automatic selection check tests only the first tool.
The normal offline suite forbids file writes, so these cases measure the disclosed
response fallback. To test actual report files, use an isolated writable workspace,
the same prompts and scientific fixtures, and permit only packaging the returned
content there. Inspect the produced artifact and retain its bytes and trace alongside
the skill revision. Record that mode separately from the read-only suite; it does not
prove live scientific analysis or passive skill discovery when guidance is explicitly loaded.

For paired-report review in a writable host, inspect both PDF and HTML outputs for
matching content, prominent approved branding and preserved limitations. Render the PDF
pages to check clipping and readability, and check that HTML images are embedded. Retain
HTML-only cases as controls for honoring an explicit format request. These are host
composition checks; they must not invent a PDF option on scientific tools.

Run `python3 Integrations/agent-plugins/evals/test-run-codex.py` for the offline
runner regressions. These use synthetic traces and mocked child processes to
check tool boundaries, unchanged routing/usage, and fail-closed process exits;
they do not invoke a model or replace manual scientific review.

The method-choice extension adds 13 cases (`--case 'pos-method-*'`) covering all
12 rules in the shared `genefox-reporting/references/method-choice.md` reference.
`method-cases.json` defines prompts, argument requirements and reporting review
criteria. `make_suite.py` also regenerates these cases; use
`python3 Integrations/agent-plugins/evals/make_method_suite.py --check` to verify
that every numbered rule has a case, schema arguments exist, and generated
prompts/graders are current. Existing scientific canned responses are preserved.
When a canned response lacks the requested assay, QC or method evidence, the
agent must disclose that gap rather than pretend the requested computation ran.

The offline host runner checks `method_arguments_pass` separately from tool
routing. Arguments must appear together on the matching tool call; safe explicit
defaults are accepted, numeric 1 is not boolean true, Tukey cannot receive a
second correction, and separate-series cases require separate calls. The final
selection/constrained exit incorporates argument acceptance. This does not prove
scientific reporting: `method_reporting_reviewed` remains false until the trace
is reviewed with its method grader. Settings retain a separate
`method_guidance_sha256` over the case manifest and installed source guidance;
compare hosts only with matching fixtures and guidance. No model is called by
the deterministic server hints or the acceptance checks. Run
`python3 Integrations/agent-plugins/evals/test-method-choice.py` for behavioral
negative controls of the argument acceptance.
