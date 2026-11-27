---
name: genefox-tcga-gene
description: TCGA and other GDC cancer cohorts, one gene — expression in tumor vs normal, by cancer type, subtype, stage, mutation or sex, correlation between two genes, transcript isoforms. Use for "is TP53 higher in breast tumors than normal tissue?", "which cancers express MYC most?" or "are ESR1 and GATA3 correlated in TCGA-BRCA?" Before presenting results, load genefox-reporting.
---

# One gene across TCGA / GDC cohorts

**Main question:** "is gene X higher in tumors than normal?" -> call `tcga_tumor_normal` with `project` and `gene`. "Which cancers express X most?" -> `tcga_pan_cancer_expression`. "Does X differ by subtype, stage or mutation?" or "are X and Y correlated?" -> `tcga_expression` (`stratify`, or `second_gene` for a pair of genes).

Cohorts are GDC project ids such as `TCGA-BRCA` (case-insensitive). If unsure which
cohorts exist, call `tcga_projects` first. Gene symbols are HGNC symbols, upper-cased.

Before choosing an analysis, normalization, test or QC exclusion, read the shared
[method-choice reference](../genefox-reporting/references/method-choice.md). Follow
its assay, inference and disclosure rules; a link here does not load the file.

Before presenting results, load the shared `genefox-reporting` skill through the host's
skill loader (in Claude Code: `genefox:genefox-reporting`), or read
[its SKILL.md](../genefox-reporting/SKILL.md) relative to this installed skill.
Follow that loaded guidance for the findings and report delivery; merely naming it
here does not load its instructions.

## Choosing the tool

| Question | Tool | Key arguments |
| --- | --- | --- |
| Distribution in one cohort, or grouped by a factor | `tcga_expression` | `project`, `gene`, `stratify` (sample_type, subtype, stage, mutation with `mutation_gene`, sex_at_birth, age_group, …), optional `stratify_secondary`; `track` = expression, cnv or methylation |
| Grouped by a derived variable (age bins, merged stages) | `tcga_expression` | `stratify_derived` in place of `stratify`: `name`, `sourceColumn` (`age_at_index`, or a case-level factor) and a `numeric_threshold` or `category_merge` rule |
| Cancer models (organoids, cell lines) or one cancer context | `tcga_expression`, `tcga_gene_signature`, `tcga_differential_expression` | Where the tool offers `selection`, use its schema for `materials`, `compare_by`, `primary_sites` and `disease_types`. See the method-choice guidance on model comparisons. |
| Expression in mutant vs wild-type tumors | `tcga_expression` | `stratify` = mutation, `mutation_gene` (the split's gene; it may differ from `gene`); see method-choice M27 |
| Correlation of two genes in one cohort | `tcga_expression` | `second_gene`, `method` = pearson or spearman |
| Tumor vs adjacent normal vs GTEx normal | `tcga_tumor_normal` | `project`, `gene` |
| Across all pan-cancer cohorts | `tcga_pan_cancer_expression` | `gene`, `sort` |
| Several cohorts on one common scale | `tcga_compare_cohorts` | `project_ids`, `gene`, `include_adjacent`, `include_gtex` |
| Transcript isoforms | `tcga_gene_isoforms` | `project`, `gene` |
| What a GDC project holds: cases, open RNA-seq, clinical completeness (any GDC project, e.g. MMRF-COMMPASS) | `gdc_project_summary` | `project`; see method-choice M31 |
| Who is in the cohort | `tcga_cohort_summary`, `tcga_cases`, `tcga_case_detail` | `project`, `variable` |
| Models vs patient material in a mixed project (HCMI, CPTAC) | `tcga_cohort_composition` | `project`; samples, cases and models are different units |
| One patient's transcriptome | `tcga_case_expression` | `project`, `case`, `metric` |
| Sample structure | `tcga_sample_pca` | `project`, `color_by`, `color_gene` |

## Notes

- Grouped results carry the screen's test line (Mann-Whitney for two groups,
  Kruskal-Wallis plus Dunn post-hoc for more) in `display`; quote it.
- Expression is log2(TPM+1) unless `axis_label` says otherwise.
- Tumor-vs-normal compares baseline tumors with adjacent normal tissue and the matched
  GTEx tissue; say which arm a statement is about.
- Pan-cancer tools fetch 65 cohorts on first use and can take minutes; later calls are fast.
- Models are never patients: compare them with patient tumors by material, never pooled,
  and relay the returned `data.method_hints`.
- For survival by expression, use the `genefox-survival` skill.

## Tools

- `tcga_projects` — the GDC cohorts and whether each tool accepts them.
- `tcga_expression` — one gene in one cohort, distribution, grouped, or correlated.
- `tcga_tumor_normal` — tumor vs adjacent normal vs GTEx normal.
- `tcga_pan_cancer_expression` — one gene across the pan-cancer cohorts.
- `tcga_compare_cohorts` — one gene across chosen cohorts on a common scale.
- `tcga_gene_isoforms` — transcript isoforms of a gene in a cohort.
- `gdc_project_summary` — any GDC project's cases, open and controlled files, open RNA cohort and clinical completeness.
- `tcga_cohort_summary` — a cohort's clinical make-up.
- `tcga_cohort_composition` — models, patient specimens and cases in a project, with the labels `selection` names.
- `tcga_cases` — a page of the cohort's case roster.
- `tcga_case_detail` — one case's clinical record and files.
- `tcga_case_expression` — one case's whole transcriptome.
- `tcga_sample_pca` — the cohort's samples on PC1 x PC2.
