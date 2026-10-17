---
type: fixed
---
{
  "caveats": [
    "Synthetic GeneFox eval fixture; no live cohort or file.",
    "Mutation frequencies are protein-altering mutated samples divided by samples assayed for the requested gene in each selected mutation profile. Named panel membership is resolved; a profiled row without a named panel assays all genes under the portal's published rule. Silent, intronic, RNA, intergenic, UTR, flank and targeted-region records are excluded, using GeneFox's shared mutation classification; an absent or unknown mutation type counts as protein-altering. Record counts retain multiple variants per sample and can exceed sample counts. Studies are separate study/sample observations: overlapping studies and multiple samples from one patient are never pooled as unique patients. Missing mutation profiles are unavailable; an empty gene-assayed cohort has no frequency. All mutation pages are retrieved within explicit bounds or the whole query is refused."
  ],
  "data": [
    {
      "gene_assayed_samples": 1000,
      "mutated_samples": 30,
      "mutation_frequency": 0.03,
      "profile_available": true,
      "protein_altering_records": 33,
      "unassayed_samples": 0,
      "untrusted_mutation_profile_id": "synthetic-study-a_mutations",
      "untrusted_sample_list_id": "synthetic-study-a_all",
      "untrusted_study_id": "synthetic-study-a"
    },
    {
      "gene_assayed_samples": 200,
      "mutated_samples": 18,
      "mutation_frequency": 0.09,
      "profile_available": true,
      "protein_altering_records": 19,
      "unassayed_samples": 0,
      "untrusted_mutation_profile_id": "synthetic-study-b_mutations",
      "untrusted_sample_list_id": "synthetic-study-b_all",
      "untrusted_study_id": "synthetic-study-b"
    }
  ],
  "deep_link_note": "The cBioPortal screen has no share link. A study the catalog maps to a GDC project opens that project in the app (open_link); a genefox://cbioportal link to a portal-served study reads \u201cPortal Study Not Yet Available\u201d in this app version.",
  "entrez_gene_id": 238,
  "files": {},
  "methods": "Mutation frequencies are protein-altering mutated samples divided by samples assayed for the requested gene in each selected mutation profile. Named panel membership is resolved; a profiled row without a named panel assays all genes under the portal's published rule. Silent, intronic, RNA, intergenic, UTR, flank and targeted-region records are excluded, using GeneFox's shared mutation classification; an absent or unknown mutation type counts as protein-altering. Record counts retain multiple variants per sample and can exceed sample counts. Studies are separate study/sample observations: overlapping studies and multiple samples from one patient are never pooled as unique patients. Missing mutation profiles are unavailable; an empty gene-assayed cohort has no frequency. All mutation pages are retrieved within explicit bounds or the whole query is refused.",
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
    },
    {
      "group": "syntheticPortal",
      "group_name": "Synthetic",
      "sample_count": 200,
      "study_id": "synthetic-study-b",
      "subtitle": "Synthetic \u00b7 200 samples",
      "untrusted_attribution": "Synthetic GeneFox eval fixture",
      "untrusted_title": "Offline synthetic study B"
    }
  ],
  "tool": "cbioportal_cross_study_mutations",
  "untrusted_gene": "ALK",
  "untrusted_mutation_types": [
    [
      "synthetic-study-a",
      "Missense_Mutation",
      "30"
    ],
    [
      "synthetic-study-a",
      "Nonsense_Mutation",
      "3"
    ],
    [
      "synthetic-study-b",
      "Missense_Mutation",
      "19"
    ]
  ],
  "untrusted_source": "Synthetic GeneFox eval fixture; synthetic-study-a / synthetic-study-b",
  "untrusted_table": {
    "headers": [
      "Study",
      "Mutation profile",
      "Sample list",
      "Availability",
      "Gene-assayed samples",
      "Mutated samples",
      "Frequency (%)",
      "No protein-altering call",
      "Protein-altering records",
      "Unassayed samples"
    ],
    "rows": [
      [
        "synthetic-study-a",
        "synthetic-study-a_mutations",
        "synthetic-study-a_all",
        "complete",
        "1000",
        "30",
        "3.0000",
        "970",
        "33",
        "0"
      ],
      [
        "synthetic-study-b",
        "synthetic-study-b_mutations",
        "synthetic-study-b_all",
        "complete",
        "200",
        "18",
        "9.0000",
        "182",
        "19",
        "0"
      ]
    ]
  }
}
