# Code guide

## Current expanded study

Start with `run_extension.py`. It verifies the original and extension source manifests, rebuilds derived extension outputs from scratch, and executes acquisition, classification, store and household analysis, sensitivity checks, reproduction checks and reporting. Source data remain under ignored `data/raw` and `data/processed` paths. Raw records are never published.

| Module in `extensions/v2/` | Responsibility |
|---|---|
| `acquire.py` | Download missing pinned source files and verify SHA-256 before conversion |
| `scope.py` | Metadata-only inclusion rules, product labels and separate household crosswalks |
| `prepare.py` | Streaming conversion, key/scope audits, past-only calendar reference-price panels |
| `engine.py` | Matched recurring-sale contrasts and distinct zero-preserving follow-up |
| `households.py` | Purchaser-conditional fixed-effect quantity, timing and follow-up associations |
| `robustness.py` | Uniform nine-specification grid, weighting, influence and clustering checks |
| `category_totals.py` | Secondary fixed-pre-event-assortment diagnostic |
| `checks.py` | Recompute main event tables and compare unchanged detergent scope to initial results |
| `reporting.py` | Assemble aggregate tables, Holm corrections, cumulative-identity checks and the comparison figure |

`specification.json` records the protocol; it is not an executable parameter loader. Change the corresponding functions deliberately when changing an estimand, and rerun the full entry point. Low-support candidates are retained with flags. Missing inputs, checksum failures and inconsistent results stop execution.

## Follow one estimate

`prepare.panel` computes PRICE/QTY using valid records and a reference from earlier calendar weeks. `engine.product_events` identifies bounded sale episodes, matches same-UPC stores using earlier demand, and subtracts the four-week pre-event average difference. During-sale S totals all sale weeks; post terms are individual weeks measured from the sale end.

`src/event_study.py` supplies shared cluster-covariance and cumulative-summary functions. The complete-price engine is tested against the initial estimator. All cumulative and ratio intervals use the full coefficient covariance. Publication reporting adds Holm p-values; it does not relabel individual confidence intervals as multiplicity-adjusted.

Household identifiers and event-control paths remain in ignored intermediate files. Household models use receipt discounts conditional on purchase; they do not recover exposure for nonbuyers. Same-day aggregation and restricted waiting times keep multiple baskets and nonreturners from being mishandled.

## Original study and outputs

`run_analysis.py` and `src/` reproduce the initial two-type study, household-source feasibility gate and original plots. Its results are preserved under `results/tables` and `results/figures`; current expanded outputs are under `results/extension_v2`. Shared numerical functions remain in `src/` rather than being duplicated.

The default `python -m pytest` runs both original and extension tests. Synthetic fixtures validate calculations only and never contribute empirical observations.
