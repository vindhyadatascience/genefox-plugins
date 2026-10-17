---
type: fixed
---
{
  "tool": "cbioportal_significantly_mutated_genes",
  "portal": "public",
  "untrusted_study_id": "fixture_public_study",
  "data": {
    "published_records": 1,
    "method": "MutSig (generic portal endpoint)",
    "algorithm_version": null,
    "original_bound_notation": null,
    "bases_covered": null
  },
  "untrusted_records": [
    {
      "untrusted_study_id": "fixture_public_study",
      "entrez_gene_id": 1,
      "untrusted_gene": "GENE1",
      "provider_rank": 1,
      "provider_mutations": 29,
      "p_value_exact_source": "1e-5000",
      "q_value_exact_source": "0.10000000000000000000000000000001",
      "untrusted_source_json": "{\"studyId\":\"fixture_public_study\",\"entrezGeneId\":1,\"hugoGeneSymbol\":\"GENE1\",\"rank\":1,\"numberOfMutations\":29,\"pValue\":1e-5000,\"qValue\":0.10000000000000000000000000000001}"
    }
  ],
  "untrusted_result_table": {
    "headers": [
      "Study",
      "Entrez gene ID",
      "Gene",
      "Provider rank",
      "Mutations (provider)",
      "p (exact source)",
      "q (exact source)"
    ],
    "rows": [
      [
        "fixture_public_study",
        "1",
        "GENE1",
        "1",
        "29",
        "1e-5000",
        "0.10000000000000000000000000000001"
      ]
    ]
  },
  "untrusted_source_table": {
    "headers": [
      "Record",
      "Original source record (JSON)"
    ],
    "rows": [
      [
        "1",
        "{\"studyId\":\"fixture_public_study\",\"entrezGeneId\":1,\"hugoGeneSymbol\":\"GENE1\",\"rank\":1,\"numberOfMutations\":29,\"pValue\":1e-5000,\"qValue\":0.10000000000000000000000000000001}"
      ]
    ]
  },
  "sources": [],
  "untrusted_source": "Synthetic offline cBioPortal MutSig fixture; no live query or brca_tcga finding.",
  "methods": "Provider ranks, mutation counts and exact p/q numerical JSON tokens; no recomputation. Algorithm version, original bounds and bases covered are unavailable from this fixture. Published endpoint records are not the complete original tested gene universe.",
  "caveats": [
    "Synthetic offline mock, not a live biological finding.",
    "No report files were returned in this fixed mock; use a permitted host to create and inspect matching PDF/HTML, or disclose file-creation limits."
  ],
  "files": {}
}
