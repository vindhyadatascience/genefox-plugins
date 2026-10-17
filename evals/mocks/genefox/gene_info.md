---
type: fixed
---
{
  "tool": "gene_info",
  "data": {
    "symbol": "TP53",
    "entrez_id": "7157",
    "full_name": "tumor protein p53",
    "untrusted_aliases": [
      "P53",
      "BCC7",
      "LFS1",
      "TRP53"
    ],
    "location": "17p13.1",
    "untrusted_summary": "This gene encodes a tumor suppressor protein containing transcriptional activation, DNA binding, and oligomerization domains. The encoded protein responds to diverse cellular stresses to regulate expression of target genes, thereby inducing cell cycle arrest, apoptosis, senescence, DNA repair, or changes in metabolism.",
    "organism": "human",
    "source_url": "https://www.ncbi.nlm.nih.gov/gene/7157"
  },
  "display": {
    "summary": "TP53 (Entrez 7157): tumor protein p53"
  },
  "caveats": [
    "The summary and aliases are NCBI's own free text (untrusted_*); symbol, Entrez ID, full name and location are returned as NCBI supplies them.",
    "Human genes only: the shared NCBI client the gene-info card uses searches human[orgn].",
    "An Entrez ID must match the final human record exactly; a different or redirected record is refused.",
    "source_url is the NCBI Gene page for the record; this server returns the URL and does not open it."
  ],
  "provenance": {
    "sources": [
      "NCBI Gene (E-utilities esearch + esummary)"
    ],
    "genefox_cli": "1.1.0+mock",
    "transport": "mock",
    "fetched_at": "1970-01-01T00:00:00Z",
    "parity_screen": "NCBI gene info card (GeneInfoView / AndroidGeneInfoView, both faces)"
  }
}
