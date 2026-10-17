---
type: fixed
---
{
  "tool": "cbioportal_mutation_burden",
  "untrusted_study_id": "synthetic-study",
  "untrusted_attribute_id": "TMB_NONSYNONYMOUS",
  "data": {
    "domain": "provider TMB (nonsynonymous)",
    "untrusted_units": "not supplied; no unit inferred",
    "untrusted_assay": "not supplied",
    "untrusted_provider_source": "not supplied",
    "values": [
      {
        "untrusted_sample_id": "S1",
        "untrusted_original_value": "4.2500",
        "provider_value": 4.25
      }
    ],
    "computed_tmb": null,
    "sequenced_megabase_denominator": null
  },
  "untrusted_result_table": {
    "headers": [
      "Sample",
      "Patient (provider)",
      "Attribute ID",
      "Domain",
      "Value (original text)",
      "Label (provider)",
      "Units (provider)",
      "Assay (provider)",
      "Source (provider)"
    ],
    "rows": [
      [
        "S1",
        "not supplied",
        "TMB_NONSYNONYMOUS",
        "provider TMB (nonsynonymous)",
        "4.2500",
        "TMB (nonsynonymous)",
        "not supplied; no unit inferred",
        "not supplied",
        "not supplied"
      ]
    ]
  },
  "caveats": [
    "Synthetic GeneFox eval fixture; no live cohort or image file.",
    "Provider-authored clinical value. Unknown units are disclosed; mutations/Mb was not inferred.",
    "Raw mutation count is distinct from burden. No TMB is computed without a documented sequenced-megabase denominator. Unavailable attributes refuse without count substitution."
  ],
  "files": {}
}
