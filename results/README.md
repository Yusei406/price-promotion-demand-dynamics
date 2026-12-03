# Results catalog

## Current seven-type analysis: `extension_v2/`

All substantive estimates use acquired source data. Tables contain aggregates, never household-level records, UPC lists or matched-control identifiers.

| Table family in `extension_v2/tables/` | Interpretation |
|---|---|
| `primary_corrected.csv` | Raw-package S, P8 and C8 for seven supported types; 21-test Holm correction |
| `household_primary_corrected.csv` | Separate 18-test household family; scope/support flags retained |
| `main_coverage.csv`, `scope_audit.csv`, `selection_funnels.csv` | Candidate selection, metadata scope and event funnels, including failed main candidates |
| `all_extension_effects.csv` | All store specifications, cumulative outcomes, ratios, revenue and pretrend diagnostics |
| `main_dynamic.csv`, `main_covariances.json` | Main event-time contrasts and full covariance matrices; S is a sale total |
| `normalized_effects.csv` | Each event divided by its own prior weekly mean before averaging |
| `all_extra_sensitivities.csv`, `stability.csv` | Weights, volume, common period, coupon tags, clusters, discount strata and UPC influence |
| `zero_coverage.csv` | Unknown-price and repeat-sale shares in the broader follow-up |
| `household_effects.csv`, `household_coverage.csv`, `household_curves.csv` | Conditional purchase models, actual sample support, and descriptive return curves |
| `category_diagnostics.csv`, `category_coverage.csv` | Fixed pre-event product universes; complete follow-up restriction and attrition |
| `completion.json`, `reproduction_checks.json`, `design_freeze.json` | Executed specification counts, repeated calculations and configuration hashes |

The repository publishes consolidated aggregates to avoid duplicating hundreds of per-model files. A full run also creates the per-model estimates and covariance files locally; these intermediates are excluded from Git. `source_audits.json` contains source-level join and validity checks.

`figures/comparison.png` is generated from normalized main-result tables. The pointwise intervals are not simultaneous, and its normalized estimates differ from the raw-package primary table. A missing offset row indicates that the denominator did not pass its positivity screen. Results for shampoo/body wash are supplementary; their main samples fail the support gate. Diagnostic and sensitivity significance is not added to the primary hypothesis family.

## Initial two-type version: `tables/` and `figures/`

These directories preserve the initial detergent/tissue findings and original household-source audit. They are not the current seven-type summary. Reproduce them with `python run_analysis.py --robustness`; reproduce the expanded study with `python run_extension.py`. The [archived report](../docs/archive/research_report_v1.md) explains their original interpretation. Classification refinements and multiplicity correction mean some current results differ.
