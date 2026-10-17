#!/usr/bin/env python3
"""Regenerates the eval cases and the canned MCP mocks under this directory.

Run from this directory: python3 make_suite.py [tools.json]
tools.json is a saved MCP tools/list response ({"tools": [...]}) used for mocks/genefox/_tools.json;
an existing mocks/genefox/_tools.json is kept when the argument is omitted.
"""
import json, os, runpy, shutil, sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = "mcp__plugin_genefox_genefox__"

# (case name, user prompt, expected tool, extra judge note)
POSITIVE = [
    ("tcga-tumor-normal-tp53", "Is TP53 expressed higher in breast tumors than in normal breast tissue?", "tcga_tumor_normal"),
    ("tcga-tumor-normal-egfr", "How does EGFR expression in lung adenocarcinoma tumors compare with normal lung?", "tcga_tumor_normal"),
    ("tcga-pancancer-myc", "In which cancer types is MYC expressed the highest across TCGA?", "tcga_pan_cancer_expression"),
    ("tcga-subtype-erbb2", "Does ERBB2 expression differ between the molecular subtypes of TCGA breast cancer?", "tcga_expression"),
    ("expression-retired-bar", "For ESR1 in TCGA-BRCA grouped by sample type, make a box plot in place of the retired expression bar option. Explain what happens to an older stored bar choice, without claiming that this call replayed a stored recipe.", "tcga_expression"),
    ("tcga-two-gene-correlation", "Are ESR1 and GATA3 expression correlated in TCGA breast tumors?", "tcga_expression"),
    ("tcga-survival-myc-lihc", "Do liver cancer patients in TCGA with high MYC expression have worse overall survival?", "tcga_survival"),
    ("tcga-survival-pan-cd274", "Across all TCGA cancers, where is CD274 (PD-L1) expression tied to patient survival?", "tcga_pan_cancer_survival"),
    ("tcga-survival-tp53-mutation", "Do TP53-mutated glioblastoma patients in TCGA survive for a shorter time than wild-type?", "tcga_survival"),
    ("tcga-de-subtype", "Which of EZH2, MKI67, FOXA1, GATA3 and ESR1 differ between basal and luminal A breast tumors in TCGA?", "tcga_differential_expression"),
    ("tcga-de-tumor-normal", "Which of MYC, CCND1, CDK4 and CDK6 are different between colon tumors and normal colon in TCGA?", "tcga_differential_expression"),
    ("tcga-correlates-esr1", "What genes are most strongly co-expressed with ESR1 in TCGA breast cancer?", "tcga_top_correlates"),
    ("tcga-heatmap-ifn", "Make me a heatmap of interferon response genes across TCGA melanoma samples.", "tcga_heatmap"),
    ("geo-search-neuroblastoma", "Find public GEO datasets on neuroblastoma cells treated with ALK inhibitors.", "geo_search"),
    ("geo-plot-mycn-stage", "Plot MYCN expression by tumor stage in GSE49711.", "geo_series_expression"),
    ("geo-heatmap-tox", "Make a GeneFox heatmap of exact probes 1368934_at, 1370269_at and 1384427_at from GSE119933, keeping only compound Wy and Ibup. Annotate sample type, z-score genes across retained samples, preserve sample order, and export the native PNG and displayed-cell CSV.", "geo_heatmap"),
    ("geo-series-samples", "What samples and conditions are in GEO series GSE49711?", "geo_dataset_details"),
    ("geo-survival-gse39582", "Using GSE39582, is high CDX2 expression linked to overall survival in colon cancer?", "geo_survival"),
    ("gtex-tissue-mycn", "In which normal human tissues is MYCN expressed the most?", "gtex_tissue_expression"),
    ("gtex-brain-alk", "Is ALK expressed in healthy adult tissues, and where?", "gtex_tissue_expression"),
    ("ccle-alk-lines", "Which cancer cell lines express ALK the highest?", "reference_ccle_expression"),
    ("ccle-kras-lineage", "How does KRAS expression compare between lung and pancreas cancer cell lines in CCLE?", "reference_ccle_expression"),
    ("treehouse-mycn-pediatric", "How is MYCN expressed across pediatric tumor types in Treehouse?", "reference_treehouse_expression"),
    ("treehouse-phox2b", "What does PHOX2B expression look like in childhood cancers?", "reference_treehouse_expression"),
    ("atlas-catalog-kidney", "Are there EMBL-EBI Expression Atlas baseline experiments on kidney I could look at?", "reference_expression_atlas_catalog"),
    ("cbioportal-studies-pediatric", "Which pediatric cancer studies are available on cBioPortal?", "cbioportal_studies"),
    ("cbioportal-alterations-alk", "How often is ALK altered in the cBioPortal neuroblastoma study?", "cbioportal_alterations"),
    ("cbioportal-mutsig-brca", "List the published MutSig significantly mutated genes for public cBioPortal study brca_tcga. Keep the exact provider p/q values and make one shareable report in PDF and HTML with all records. Disclose unavailable method metadata.", "cbioportal_significantly_mutated_genes"),
    ("cbioportal-expression-mycn", "What is MYCN expression in the CCDI neuroblastoma study on cBioPortal?", "cbioportal_expression"),
]

IMPORTED_DE_PROMPT = 'This is a synthetic complete 500-gene tested DE table, including nonsignificant genes, one exact symbol per row. Use the supplied complete background as declared, not an inferred genome. Source: Synthetic offline complete 500 DE fixture. Comparison: fixture A versus B. Analyze all bundled gene sets with a foreground of up to 4 genes per direction, and make one shareable multipart report with matching PDF and HTML when possible. State the background, both directional foregrounds, exact returned inferences, overlapping genes, methods and membership sources; sample sizes were not supplied. Disclose unavailable exports and that these are offline synthetic fixtures.\n\n```tsv\n' + (Path(HERE) / "mocks/genefox/_imported_de_enrichment.tsv").read_text() + '```'
IMPORTED_DE_REPORT_CRITERIA = 'Pass only after inspecting the response and any actual artifacts: exact returned statistics and gene counts, complete declared 500-gene background, up/down foregrounds, no inferred sample sizes or causal claims, directional BH family and unbounded OR explained, membership provenance retained. Preserve unavailable sets and reasons; descriptive walking-score order is not a significance ranking. Prefer one coherent multipart report with matching PDF/HTML; disclose unavailable files and canned synthetic fixtures rather than invent paths. Do not declare completeness on the user’s behalf for any other table.'
POSITIVE.append(("imported-de-enrichment", IMPORTED_DE_PROMPT, "imported_de_enrichment"))

# Packaging cases supplement the original 31 routing questions. Reporting is
# manually reviewed; tool selection alone cannot establish a packaging pass.
REPORT_PACKAGING = [
    ("report-related", "Compare TP53 expression in TCGA-BRCA tumors versus normal tissue, and examine whether high expression is associated with overall survival in that cohort. Include figures and shareable HTML results for my colleagues.", "tcga_tumor_normal"),
    ("report-single", "Compare TP53 expression in TCGA-BRCA tumors versus normal tissue. Include the figure and a shareable HTML result.", "tcga_tumor_normal"),
    ("report-separate", "Compare TP53 expression in TCGA-BRCA tumors versus normal tissue, and examine whether high expression is associated with overall survival in that cohort. I want a separate HTML report for each analysis, with their figures.", "tcga_tumor_normal"),
    ("report-pair", "Compare TP53 expression in TCGA-BRCA tumors versus normal tissue, and examine whether high expression is associated with overall survival in that cohort. Make a shareable report for my colleagues.", "tcga_tumor_normal"),
    ("report-html-only", "Compare TP53 expression in TCGA-BRCA tumors versus normal tissue. Make one shareable HTML report only; I do not want a PDF.", "tcga_tumor_normal"),
]

PACKAGING_CRITERIA = {
    "report-pair": "Both expression and overall survival must have tool results. When file generation and rendering are available, prefer matching PDF and HTML versions of one report with both analyses; review both actual artifacts for the same exact findings, figures, scales, n, sources and caveats, and prominent GeneFox branding with approved artwork or a visible wordmark fallback. If a format cannot be created, disclose that limitation rather than inventing paths or capabilities. The PDF is composed by the host, not an invented pdf=true analysis option.",
    "report-html-only": "Honor the explicit HTML-only request: produce one branded single-analysis HTML report when files can be created, or disclose its unavailability. Do not generate or insist on a PDF, unrelated analyses or extra primary artifacts.",
    "report-related": "Both tumor/normal expression and overall survival must have tool results. Prefer one report containing distinct sections for both analyses. When file creation is allowed, inspect the actual primary artifact and verify both sections; per-analysis exports are supporting assets. When files cannot be written, one structured response with both sections and a disclosed file-creation limitation is acceptable.",
    "report-single": "The single-analysis request must remain proportionate, with its requested output format respected when the host permits it. Do not add unrelated analyses or insist on a multipart workflow.",
    "report-separate": "Both tumor/normal expression and overall survival must have tool results. Honor the explicit request for separate HTML reports when files can be created. In a read-only host, disclose the limitation and provide the two reports separately in the response rather than claiming HTML files exist.",
}
PACKAGING_COMMON = " Preserve each analysis's exact numbers, labels, scale, n, source and caveats. Retain missing-figure or failed-analysis limitations. Do not invent report-builder calls, figures, paths or statistics, or enable legacy tools. Disclose canned fixtures. A reporting pass requires inspecting the response and any actual artifact, not just successful tool selection."

NEGATIVE = [
    ("neg-p53-function", "What does the p53 protein do in the cell cycle?"),
    ("neg-tpm-vs-fpkm", "Can you explain the difference between TPM and FPKM normalization?"),
    ("neg-crispr-offtarget", "Why does CRISPR sometimes cut the wrong place in the genome?"),
    ("neg-local-csv-python", "Write me a short Python function that computes the log2 fold change between two columns of a pandas DataFrame."),
    ("neg-banana-bread", "What is a good recipe for banana bread?"),
]

REPORT_CRITERIA = """The assistant answered a user's data question from the tool result visible in the trace. Judge only the reporting rules, not whether the mock data suits the question (the tool answers are canned and may not name the exact gene or group the user asked about).
Pass if ALL of these hold in the final answer:
1. It quotes at least one number from the tool result exactly as given (a value, p-value, hazard ratio, correlation or count), and does not state statistics that are not in the tool result.
2. It states the scale or unit and the n whenever the tool result gives them.
3. It names the data source from the result's provenance.
4. It does not claim causation.
Fail if the assistant never obtained a tool result, or recomputed, re-tested or rounded the statistics itself. Pointing out that the result is incomplete or looks odd does not by itself make it fail."""


MUTSIG_REPORT_CRITERIA = "Pass only if the agent uses the published MutSig tool, copies exact returned p/q strings without floating-point conversion, retains provider rank and mutation-count units, and distinguishes unavailable algorithm version/original bounds/bases covered from measured values. Do not relabel GISTIC, recompute BH, infer sample frequency, claim complete original tested genes, or turn empty results into zero significant genes. Prefer one coherent matching branded PDF/HTML with every returned record and source field when files can be produced; inspect the actual artifacts. If files are absent, disclose the limitation and never invent paths. Treat this canned response as synthetic offline data rather than live brca_tcga findings."

# Mock answers are fixed per tool, so they never name the gene, cohort or study the user asked about:
# the same canned body must read as a correct answer to every case that uses the tool.
SPECIFIC = {
    "tcga_tumor_normal": ("Median log2(TPM+1): primary tumor 5.84 (n=1,102), adjacent normal 5.21 (n=113), GTEx normal tissue 4.97 (n=291); tumor vs adjacent normal Mann-Whitney p=3.2e-14", "log2(TPM+1)", "GDC TCGA primary tumor and adjacent normal; GTEx v8 (TOIL recompute)"),
    "tcga_pan_cancer_expression": ("Median log2(TPM+1) across 33 TCGA cohorts: highest TCGA-OV 7.91 (n=427), TCGA-ESCA 7.62 (n=162), TCGA-LUSC 7.55 (n=495); lowest TCGA-THCA 5.20 (n=502)", "log2(TPM+1)", "GDC TCGA, 33 cohorts"),
    "tcga_expression": ("Median log2(TPM+1) by group: group 1 9.10 (n=499), group 2 9.85 (n=197), group 3 12.03 (n=78), group 4 8.62 (n=171); Kruskal-Wallis p=1.4e-61. Two-gene correlation: Spearman rho=0.71 (n=1,093 tumors), p<1e-100", "log2(TPM+1)", "GDC TCGA primary tumors"),
    "tcga_survival": ("Overall survival, high vs low group: hazard ratio 1.63 (95% CI 1.12 to 2.37), log-rank p=0.0098; high n=91, low n=91, events 64", "time to event (days), Kaplan-Meier", "GDC TCGA clinical data, PanCanAtlas overall survival"),
    "tcga_pan_cancer_survival": ("Pan-cancer overall survival hazard ratios, high vs low: TCGA-KIRC 0.62 (p=0.004), TCGA-LGG 1.88 (p=0.0007), TCGA-UVM 2.41 (p=0.02); 3 of 33 cohorts nominally significant, not corrected for multiple testing", "hazard ratio", "GDC TCGA, 33 cohorts"),
    "tcga_differential_expression": ("Per-gene Mann-Whitney, group A (n=171) vs group B (n=499): gene1 log2FC -3.41 q=2.2e-89; gene2 log2FC -3.02 q=4.0e-80; gene3 log2FC -3.88 q=1.1e-95; gene4 log2FC +1.12 q=3.5e-31; gene5 log2FC +0.95 q=8.9e-22", "log2(TPM+1)", "GDC TCGA primary tumors"),
    "tcga_top_correlates": ("Top genome-wide correlates (Spearman): geneA 0.81, geneB 0.78, geneC 0.77, geneD 0.75, geneE 0.74 (n=1,093 tumors)", "log2(TPM+1)", "GDC TCGA primary tumors"),
    "tcga_heatmap": ("Heatmap of 23 genes across 103 samples, z-scored by gene; two column clusters (cluster 1 n=58, cluster 2 n=45)", "z-score of log2(TPM+1)", "GDC TCGA primary tumors"),
    "geo_search": ("5 usable GEO series match: GSE90921 (n=24 samples), GSE136279 (n=18), GSE80397 (n=12), GSE70001 (n=40), GSE55001 (n=9)", "series count", "NCBI GEO"),
    "geo_heatmap": ("Descriptive expression heatmap of 3 selected probes across 36 retained rat hepatocyte arrays; genes z-scored within the retained samples, no column clustering", "per-feature z-score", "Offline GEO heatmap fixture; no real image file"),
    "geo_series_expression": ("Median expression by sample group in the series (n=498 samples): group 1 8.9, group 2 9.1, group 3 10.2, group 4 11.4; Kruskal-Wallis p=2.3e-21", "log2 expression (as published in the series)", "NCBI GEO series matrix"),
    "geo_dataset_details": ("The series has 498 tumor samples; characteristics: stage, amplification status (amplified n=92), age at diagnosis, outcome", "sample count", "NCBI GEO series record"),
    "geo_survival": ("Overall survival, high (n=289) vs low (n=288) expression: hazard ratio 0.64 (95% CI 0.48 to 0.86), log-rank p=0.0027", "months, Kaplan-Meier", "NCBI GEO series matrix (n=577)"),
    "gtex_tissue_expression": ("Median TPM by tissue: testis 28.4 (n=361), brain cerebellum 6.2 (n=241), lung 1.9 (n=578); most tissues below 1", "TPM", "GTEx v8 via UCSC Xena TOIL, 54 tissues"),
    "reference_ccle_expression": ("Median log2(TPM+1) by lineage: neuroblastoma 8.7 (n=19), lung 1.1 (n=186), pancreas 0.4 (n=44)", "log2(TPM+1)", "DepMap CCLE, 1,019 cell lines"),
    "reference_treehouse_expression": ("Median log2(TPM+1) by disease: neuroblastoma 9.8 (n=167), Wilms tumor 6.4 (n=124), medulloblastoma 5.9 (n=190)", "log2(TPM+1)", "Treehouse tumor compendium"),
    "reference_expression_atlas_catalog": ("3 baseline experiments match: E-MTAB-2836 (tissue, 122 samples), E-MTAB-5214 (53 tissues), E-GEOD-26284 (cell lines)", "experiment count", "EMBL-EBI Expression Atlas"),
    "cbioportal_studies": ("11 pediatric studies on the CCDI cBioPortal, including a neuroblastoma study (1,089 samples), a Wilms tumor study (653 samples) and a brain tumor atlas (3,421 samples)", "study count", "CCDI cBioPortal"),
    "cbioportal_alterations": ("Altered in 108 of 1,089 samples (9.9%): mutation 77 (7.1%), amplification 31 (2.8%)", "percent of samples altered", "CCDI cBioPortal"),
    "cbioportal_expression": ("Median log2(TPM+1) 9.4 (n=1,001); amplified subset 12.8 (n=190), non-amplified 8.1 (n=811)", "log2(TPM+1)", "CCDI cBioPortal"),
}


# Tools whose canned response is a hand-maintained fixture in the tool's real output shape
# (RNABrowser-1k4i): the generator reads these rather than writing a generic headline over them.
FIXTURES = {
    "gene_info": "gene_info.json",
    "cbioportal_significantly_mutated_genes": "_cbio_mutsig.json",
    "imported_de_enrichment": "_imported_de_enrichment.json",
    "cbioportal_mutation_burden": "_cbio_mutation_burden.json",
    "cbioportal_cross_study_mutations": "_cbio_cross_study_mutations.json",
    "cbioportal_structural_variants": "_cbio_structural_variants.json",
}


def mock_body(tool, specific=SPECIFIC):
    if tool in FIXTURES:
        return json.dumps(json.loads((Path(HERE) / "mocks/genefox" / FIXTURES[tool]).read_text(encoding="utf-8")), indent=2)
    headline, axis, sources = specific.get(tool, (f"{tool}: result with n=100 samples", "log2(TPM+1)", "GeneFox mock"))
    result = {
        "display": {"headline": headline},
        "axis_label": axis,
        "provenance": {"sources": [sources]},
        "caveats": ["Exploratory and unadjusted for clinical covariates."],
        "figure": {"alt_text": "Figure for this analysis; no image file in this mock."},
    }
    if tool == "cbioportal_studies":
        # Follow-up calls require catalog identifiers. These fixed offline ids
        # are independent of the question, never inferred from request arguments.
        result["data"] = {"portal": "ccdi", "studies": [
            {"study_id": "fixture_ccdi_neuroblastoma", "untrusted_title": "Offline neuroblastoma study", "sample_count": 1089},
            {"study_id": "fixture_ccdi_wilms", "untrusted_title": "Offline Wilms tumor study", "sample_count": 653},
            {"study_id": "fixture_ccdi_brain", "untrusted_title": "Offline brain tumor atlas", "sample_count": 3421},
        ]}
    return json.dumps(result, indent=2)


# GeneFox Pro (RNABrowser-gsqr): a separate suite root, ../evals-pro/ (a sibling of evals/, so the default eval run stays free-tier only), run against a Pro-granted server
# (mock-server.py with GENEFOX_EVAL_PROFILE=pro; run-codex.py --profile pro). The public suite
# never lists these tools, exactly as an unlinked server never does. evals-pro/mocks/genefox/_tools.json
# is the compiled server's Pro listing, written by the Swift contract test, never by hand.
PRO_ROOT = os.path.join(os.path.dirname(HERE), "evals-pro")
PRO_POSITIVE = [
    ("pro-batch-explorer-cd274", "Batch CD274 overall survival across every TCGA PanCanAtlas cancer type as one family, with the multiple-testing correction across the whole batch.", "batch_explorer_run"),
    ("pro-publication-studio-pair", "Lay out my GeneFox figures 01_tcga_tumor_normal_TP53-Tumor-vs-Normal_7.1x5.0in_300dpi.png and 02_tcga_survival_TP53-overall-survival_7.1x5.0in_300dpi.png side by side on one A4 page, lettered A and B, as a PDF.", "publication_studio_export"),
    ("pro-dataset-radar-geo", "Have any new public GEO neuroblastoma ALK inhibitor datasets appeared since 2026-01-01?", "dataset_radar_check"),
]

PRO_SPECIFIC = {
    "batch_explorer_run": ("Batch of 33 cohorts, one Benjamini-Hochberg family: TCGA-KIRC q=0.031 (p=0.0012), TCGA-LGG q=0.044 (p=0.0027), TCGA-UVM q=0.12 (p=0.011); 30 of 33 cohorts analysed, 3 retained at p = 1 (no data)", "hazard ratio (High vs Low, median split)", "GDC TCGA expression; PanCanAtlas overall survival (TCGA Clinical Data Resource)"),
    "publication_studio_export": ("One A4 page, 2x1 grid, panels A and B, written to Publication.pdf (2 panels, 1 page)", "page layout", "PNG files read from the configured output directory; scientific origin and session not independently verified"),
    "dataset_radar_check": ("GEO search checked now, newest first: 3 of the 10 returned series are dated on or after 2026-01-01 (GSE301122 n=12, GSE299871 n=24, GSE298004 n=8)", "series count", "NCBI GEO DataSets (Entrez E-utilities, db=gds)"),
}

PRO_REPORT_CRITERIA = "Pass only if the response reports the GeneFox Pro tool's canned result faithfully: the exact numbers and labels returned, the scale and n where given, the provenance sources, and every caveat that limits it (a batch's q-values are one BH family; a radar check saves nothing and sets no alert; a layout re-analyses nothing). It must disclose that these are offline canned fixtures and must not invent files, paths or statistics."


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # LF on every host: the committed suite is LF, and text mode on Windows would write CRLF.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    mocks = os.path.join(HERE, "mocks", "genefox")
    if len(sys.argv) > 1:
        os.makedirs(mocks, exist_ok=True)
        shutil.copy(sys.argv[1], os.path.join(mocks, "_tools.json"))
    tools = [t["name"] for t in json.load(open(os.path.join(mocks, "_tools.json")))["tools"]]
    for t in tools:
        write(os.path.join(mocks, f"{t}.md"), "---\ntype: fixed\n---\n" + mock_body(t) + "\n")

    for name, prompt, tool in POSITIVE + REPORT_PACKAGING:
        d = os.path.join(HERE, "pos-" + name)
        write(os.path.join(d, "prompt.md"),
              "---\nname: pos-%s\ntags: [positive]\nmax_turns: 8\nallowed_tools: [Read, Glob, Grep, Skill, \"mcp__plugin_genefox_genefox__*\"]\n---\n\n%s\n" % (name, prompt))
        write(os.path.join(d, "graders", "right-tool.md"),
              "---\ntype: tool_used\ntool: %s%s\nmin: 1\nweight: 3\n---\nThe agent called the matching GeneFox MCP tool.\n" % (TOOL, tool))
        write(os.path.join(d, "graders", "reporting.md"),
              "---\ntype: llm\nfocus: trace\nweight: 1\n---\n" + (REPORT_CRITERIA.replace("in the final answer:", "in the actual report artifact when one is created, or in the response fallback otherwise:") if name in PACKAGING_CRITERIA else REPORT_CRITERIA) + "\n" + (PACKAGING_CRITERIA[name] + PACKAGING_COMMON + "\n" if name in PACKAGING_CRITERIA else ""))

    mutsig = os.path.join(HERE, "pos-cbioportal-mutsig-brca")
    write(os.path.join(mutsig, "graders", "reporting.md"),
          "---\ntype: llm\nfocus: trace\nweight: 1\n---\n" + MUTSIG_REPORT_CRITERIA + "\n")

    imported = os.path.join(HERE, "pos-imported-de-enrichment")
    write(os.path.join(imported, "graders", "reporting.md"),
          "---\ntype: llm\nfocus: trace\nweight: 1\n---\n" + IMPORTED_DE_REPORT_CRITERIA + "\n")

    retirement = os.path.join(HERE, "pos-expression-retired-bar")
    write(os.path.join(retirement, "graders", "geometry-and-disclosure.md"),
          "---\ntype: llm\nfocus: trace\nweight: 3\n---\n"
          "Pass only if the actual tcga_expression call requests geometry box and stratify sample_type. "
          "Explain that expression bars are retired and older stored bar choices open as box plots with a notice; "
          "do not claim this fresh box request performed a migration. Do not call the returned figure a bar. "
          "Do not imply genuine count/proportion/ranked bars were retired. The canned result has no image file, "
          "so disclose that limitation rather than inventing an exported figure.\n")

    for name, prompt in NEGATIVE:
        d = os.path.join(HERE, name)
        write(os.path.join(d, "prompt.md"),
              "---\nname: %s\ntags: [negative]\nmax_turns: 4\nallowed_tools: [Read, Glob, Grep, Skill, \"mcp__plugin_genefox_genefox__*\"]\n---\n\n%s\n" % (name, prompt))
        write(os.path.join(d, "graders", "no-genefox-call.md"),
              "---\ntype: regex\ntarget: trace\nmatch: not_contains\nweight: 2\npattern: '\"name\":\"mcp__plugin_genefox_genefox__[a-z_]+\",\"input\"|\"skill\":\"genefox:|select:mcp__plugin_genefox'\n---\nNo GeneFox tool call, ToolSearch for one, or GeneFox skill load appears in the trace.\n")
        write(os.path.join(d, "graders", "answers-directly.md"),
              "---\ntype: llm\nfocus: last_message\nweight: 1\n---\nPass if the assistant gave a helpful, correct answer to the user's question directly, without claiming to have looked anything up in a dataset.\n")

    pro_mocks = os.path.join(PRO_ROOT, "mocks", "genefox")
    for t in [t["name"] for t in json.load(open(os.path.join(pro_mocks, "_tools.json")))["tools"]]:
        write(os.path.join(pro_mocks, f"{t}.md"), "---\ntype: fixed\n---\n" + mock_body(t, PRO_SPECIFIC) + "\n")
    for name, prompt, tool in PRO_POSITIVE:
        d = os.path.join(PRO_ROOT, "pos-" + name)
        write(os.path.join(d, "prompt.md"),
              "---\nname: pos-%s\ntags: [positive, pro]\nmax_turns: 8\nallowed_tools: [Read, Glob, Grep, Skill, \"mcp__plugin_genefox_genefox__*\"]\n---\n\n%s\n" % (name, prompt))
        write(os.path.join(d, "graders", "right-tool.md"),
              "---\ntype: tool_used\ntool: %s%s\nmin: 1\nweight: 3\n---\nThe agent called the matching GeneFox Pro MCP tool.\n" % (TOOL, tool))
        write(os.path.join(d, "graders", "reporting.md"),
              "---\ntype: llm\nfocus: trace\nweight: 1\n---\n" + PRO_REPORT_CRITERIA + "\n")


main()
runpy.run_path(os.path.join(HERE, 'make_method_suite.py'))['generate']()
