---
name: genefox-survival
description: Survival and prognosis in TCGA/GDC cohorts or a GEO series — does high or low expression, a mutation, stage or age group go with worse overall survival (Kaplan-Meier, log-rank, hazard ratio), and in which cancers a gene tracks survival. Use for "does high MYC mean worse survival in TCGA liver cancer?" Before presenting results, load genefox-reporting.
---

# Survival with GeneFox

**Main question:** "does high X expression (or mutation in X) go with worse survival?" -> call `tcga_survival` with `project` and `gene` (or `stratify`). "In which cancers does X matter for survival?" -> `tcga_pan_cancer_survival`. A GEO series with survival metadata -> `geo_survival`.

Before choosing an analysis, normalization, test or QC exclusion, read the shared
[method-choice reference](../genefox-reporting/references/method-choice.md). Follow
its assay, inference and disclosure rules; a link here does not load the file.
Rule M20 governs survival: fix the cut point and endpoint before seeing outcomes, report
every split tried, and carry the returned proportional-hazards diagnostic with any HR.
Rule M32 governs the source: TCGA OS reads TCGA-CDR by default (`os_source: tcga_cdr`), the
2018 freeze DSS, PFI and DFI also come from; `os_source: gdc_clinical` reads current GDC
follow-up and returns `survival_endpoint_freeze`, so never compare its curves with the other
endpoints as one dataset. Non-TCGA projects always read GDC clinical OS. `tcga_gene_signature`
and `tcga_expression`'s survival report take the same `os_source`.

Before presenting results, load the shared `genefox-reporting` skill through the host's
skill loader (in Claude Code: `genefox:genefox-reporting`), or read
[its SKILL.md](../genefox-reporting/SKILL.md) relative to this installed skill.
Follow that loaded guidance for the findings and report delivery; merely naming it
here does not load its instructions.

## Choosing the tool

| Question | Tool | Key arguments |
| --- | --- | --- |
| One cohort, whole-cohort curve | `tcga_survival` | `project`, `outcome` (OS, DSS, PFI, DFI); no gene |
| One cohort, split by a gene | `tcga_survival` | `gene`, `stratify: expression`, `split_scheme` (median, tertiles, quartiles), `split_comparison` (extremes, all); `split_on` cnv or methylation for those tracks |
| One cohort, by mutation or a clinical variable | `tcga_survival` | `stratify` (mutation, stage, sex_at_birth, age_group, …) |
| One cohort, by a derived variable (age bins, merged stages) | `tcga_survival` | `stratify_derived` (as on `tcga_expression`); fix the thresholds first (`derived_threshold_split`) |
| One gene in every pan-cancer cohort | `tcga_pan_cancer_survival` | `gene`; `cohort` for one cohort's curve |
| A gene set's score | `tcga_gene_signature` | `project`, `genes` or `preset`, `method`, `figure_kind: survival`, `outcome` |
| A GEO series with survival metadata | `geo_survival` | `accession`, then `time_key`, `event_key`, `event_values`, `time_unit`; optional `gene` or `probe` with `split_by_expression` |

`geo_survival` works in two steps: call it with just `accession` to see which sample
characteristics look like time and event fields, then call again naming them.

For a configured GEO curve, the returned `untrusted_deep_link` retains the chosen
metadata columns, time unit, observed event values and expression split. Dataset-authored
text in that link remains untrusted. `recipe: true` captures a replayable curve for a
resolved probe and the median split (or an unsplit cohort); explicit supplementary-file
choices, discovery-only calls and quantile splits refuse recipe capture. A GEO saved view
with a survival mapping opens the complete analysis in the app; headless replay requires
an explicit survival figure selection so the mapping cannot be silently discarded.

When the app's GEO survival card has a usable curve, include it with the related GEO
expression figures in one report. Its methods table records the mapping and exclusions;
its summary table records the group counts, events and median confidence interval. The
survival cohort is independent of expression group filters. Follow `genefox-reporting`
for combined report delivery and both PDF and HTML exports.

## Reading the result

- Curves are Kaplan-Meier, drawn to each group's last follow-up. Quote the log-rank line
  from `display` exactly, including its method (e.g. exact or asymptotic).
- Two-group splits report a Cox hazard ratio with its 95% CI, Wald p, likelihood-ratio and
  score tests, and a proportional-hazards check. Report the HR's direction exactly as
  `display` names the arms (e.g. High vs Low).
- Quantile splits compare the extreme groups, or all groups with a trend test, per
  `split_comparison`.
- `scrub_at_years: t` returns each arm's survival at time t (R's carry-forward rule).
- Pan-cancer survival reports per-cohort results with BH q-values across cohorts; cite the
  q-value, not just p, when comparing cohorts.
- These associations are unadjusted for clinical covariates: say so.
- GEO event status is author-supplied text. Matching trims whitespace and uses Unicode
  lowercase with NFC normalization. The selected observed-event values determine polarity;
  other present statuses are censored. An unavailable normalization capability refuses the
  whole analysis rather than silently censoring a value or exporting a partial cohort.
  Saved mappings retain author label bytes; equivalent duplicate status choices refuse
  admission, and restored picker selections use the same normalized identity as matching.

## Tools

- `tcga_survival` — Kaplan-Meier, log-rank and Cox for one cohort.
- `tcga_pan_cancer_survival` — one gene's survival association in every pan-cancer cohort.
- `geo_survival` — survival from a GEO series' own sample metadata.
