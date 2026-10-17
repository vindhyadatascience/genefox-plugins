---
type: fixed
---
{
  "caveats": [
    "Synthetic GeneFox eval fixture; no live cohort or file.",
    "Structural-variant frequency is samples with at least one returned record involving either partner of the requested gene divided by samples assayed for that gene in the selected structural-variant profile. Named panel membership is resolved before querying. A profiled row without a named panel follows the portal's all-gene coverage rule. Samples, patients and records are distinct units; multiple records in one sample count once for frequency. The source-fusion-class subset contains only records whose Class equals FUSION ignoring ASCII case. Event_Info and Annotation are free text retained verbatim, never interpreted as independent fusion validation; missing or NA classes are not classified as fusions. No breakpoint orientation or coordinates establish a fusion. Source numeric -1 and text NA remain authored sentinels, not coordinates. The singular structural-variant/fetch endpoint has no documented pagination: exact disjoint sample/profile batches retrieve the whole filtered responses within cumulative byte and record budgets, or the entire query is refused. All source fields, including namespace columns, are retained as canonical JSON; missing fields remain missing. Annotation JSON numeric formatting is canonicalized. Missing profiles or empty gene-assayed cohorts have unavailable frequencies, never zero."
  ],
  "data": {
    "gene_assayed_samples": 1000,
    "profile_available": true,
    "returned_records": 2,
    "source_fusion_class_samples": 0,
    "sv_affected_samples": 2,
    "sv_frequency": 0.002,
    "unassayed_samples": 0
  },
  "deep_link_note": "The cBioPortal screen has no share link. A study the catalog maps to a GDC project opens that project in the app (open_link); a genefox://cbioportal link to a portal-served study reads \u201cPortal Study Not Yet Available\u201d in this app version.",
  "entrez_gene_id": 238,
  "files": {},
  "methods": "Structural-variant frequency is samples with at least one returned record involving either partner of the requested gene divided by samples assayed for that gene in the selected structural-variant profile. Named panel membership is resolved before querying. A profiled row without a named panel follows the portal's all-gene coverage rule. Samples, patients and records are distinct units; multiple records in one sample count once for frequency. The source-fusion-class subset contains only records whose Class equals FUSION ignoring ASCII case. Event_Info and Annotation are free text retained verbatim, never interpreted as independent fusion validation; missing or NA classes are not classified as fusions. No breakpoint orientation or coordinates establish a fusion. Source numeric -1 and text NA remain authored sentinels, not coordinates. The singular structural-variant/fetch endpoint has no documented pagination: exact disjoint sample/profile batches retrieve the whole filtered responses within cumulative byte and record budgets, or the entire query is refused. All source fields, including namespace columns, are retained as canonical JSON; missing fields remain missing. Annotation JSON numeric formatting is canonicalized. Missing profiles or empty gene-assayed cohorts have unavailable frequencies, never zero.",
  "portal": "public",
  "sources": [
    {
      "group": "syntheticPortal",
      "group_name": "Synthetic",
      "sample_count": 1000,
      "study_id": "synthetic-study-a",
      "subtitle": "Synthetic \u00b7 1000 samples",
      "untrusted_attribution": "Synthetic GeneFox eval fixture",
      "untrusted_title": "Offline synthetic study A"
    }
  ],
  "tool": "cbioportal_structural_variants",
  "untrusted_gene": "ALK",
  "untrusted_molecular_profile_id": "synthetic-study-a_structural_variants",
  "untrusted_record_table": {
    "headers": [
      "Record",
      "Sample",
      "Patient",
      "Partner 1 (Entrez)",
      "Partner 2 (Entrez)",
      "Site 1 (source)",
      "Site 2 (source)",
      "Reference genome",
      "Source Class",
      "Source Event_Info"
    ],
    "rows": [
      [
        "1",
        "SYN-S1",
        "SYN-P1",
        "GENE1 (1)",
        "PARTNER (2)",
        "1:1000",
        "2:2000",
        "GRCh37",
        "FUSION",
        "GENE1-PARTNER Fusion"
      ],
      [
        "2",
        "SYN-S2",
        "SYN-P2",
        "GENE1 (1)",
        "PARTNER (2)",
        "1:1000",
        "2:2000",
        "GRCh37",
        "FUSION",
        "GENE1-PARTNER Fusion"
      ]
    ]
  },
  "untrusted_records": [
    {
      "has_source_fusion_class": false,
      "untrusted_molecular_profile_id": "synthetic-study-a_structural_variants",
      "untrusted_patient_id": "SYN-P1",
      "untrusted_sample_id": "SYN-S1",
      "untrusted_source_json": "{\"eventInfo\": \"GENE1-PARTNER Fusion\", \"molecularProfileId\": \"synthetic-study-a_structural_variants\", \"ncbiBuild\": \"GRCh37\", \"variantClass\": \"FUSION\", \"comments\": \"synthetic\"}",
      "untrusted_study_id": "synthetic-study-a"
    },
    {
      "has_source_fusion_class": false,
      "untrusted_molecular_profile_id": "synthetic-study-a_structural_variants",
      "untrusted_patient_id": "SYN-P2",
      "untrusted_sample_id": "SYN-S2",
      "untrusted_source_json": "{\"eventInfo\": \"GENE1-PARTNER Fusion\", \"molecularProfileId\": \"synthetic-study-a_structural_variants\", \"ncbiBuild\": \"GRCh37\", \"variantClass\": \"FUSION\", \"comments\": \"synthetic\"}",
      "untrusted_study_id": "synthetic-study-a"
    }
  ],
  "untrusted_sample_list_id": "synthetic-study-a_all",
  "untrusted_source": "Synthetic GeneFox eval fixture; synthetic-study-a",
  "untrusted_study_id": "synthetic-study-a",
  "untrusted_summary_table": {
    "headers": [
      "Study",
      "Structural-variant profile",
      "Sample list",
      "Availability",
      "Gene-assayed samples",
      "SV-affected samples",
      "SV frequency (%)",
      "Returned records",
      "Source fusion Class samples",
      "Unassayed samples"
    ],
    "rows": [
      [
        "synthetic-study-a",
        "synthetic-study-a_structural_variants",
        "synthetic-study-a_all",
        "complete",
        "1000",
        "2",
        "0.2000",
        "2",
        "0",
        "0"
      ]
    ]
  }
}
