# Execution and validation record

Validation performed on 2026-12-04. All checks below were executed; they are not a promise of independent review or causal identification.

## Reproduction

A second project directory started with empty processed-data and results directories and access only to the same checksum-verified raw files. `python run_analysis.py --robustness` completed from source conversion through all main, household, category and sensitivity analyses. Final housekeeping fixed tied audit-table row ordering and separated reference-specification audit filenames. Two tissue lines with negative reconstructed customer payment were excluded; the affected household pipeline, audit steps and figures were rerun in both directories.

**All 48 distributed CSV tables match**, at relative/absolute numerical tolerance 1e−10, between the original and the fresh calculation after these final updates. The initial comparison found only ordering differences in three audit tables; explicit tie-breaks resolved them without changing their contents. Cumulative accounting S+P(H)=C(H) passes for all **106** reported specification/outcome/horizon combinations.

This is a fresh-directory reproduction on the same machine, not an independently conducted replication. A separate clean Python 3.12 virtual environment successfully installed the declared requirements and passed the full unit-test suite. A full empirical run in that second environment was not additionally repeated. Raw downloads were performed and verified during initial acquisition; the fresh calculation reused those identical bytes rather than claiming a second network download.

## Automated checks

`python -m pytest` passes **13 tests** in both the working environment and the clean virtual environment. Small artificial fixtures cover:

- positive-discount price accounting, coupon matching and invalid quantities;
- unknown prices versus observed nonsale status;
- consecutive sale runs, exact boundaries, repeated sales and incomplete windows;
- prevention of product-join duplication;
- matched event contrasts with known common calendar changes and known cumulative arithmetic;
- cluster covariance, including covariance between cumulative components;
- retaining purchases without a next purchase in the 56-day restricted outcome;
- prior-calendar reference prices excluding current/future observations, multipurchase price conversion, and zero-sales price handling;
- checksum failure before source conversion.

These fixtures are not empirical evidence. All research figures and estimates come from the acquired source files.

## Data and result review

Source row counts, nulls, key duplicates, joins, price signs, quantity definitions, reference-price coverage and promotion-key multiplicity were audited. The failed completejourney store-event gate is retained. The main store samples' reliance on positive-sales price windows is prominently disclosed. Timing models retain nonreturning purchasers and avoid selecting on future household activity.

Aggregate-output schemas were checked for household/product/store identifiers and matched-control paths. Markdown relative links were checked. Raw files, keyed intermediates, credentials and local machine paths are excluded from the upload. Figures were generated from numerical outputs and visually checked for readable labels and confidence intervals. Main README numbers were checked against exported tables.

No claim is made that pretrend/placebo checks remove promotion endogeneity. No original-paper numerical replication, true inventory measurement, fresh-versus-storable causal comparison, or profit optimization was performed. Several sensitivity checks weaken the post-sale-dip interpretation and remain in the results.

## Release scope

Public distribution is limited to original code, documentation and aggregate results; source data and record-level intermediates remain excluded. The MIT license applies to original code; source-specific academic-use conditions and acknowledgments remain applicable.
