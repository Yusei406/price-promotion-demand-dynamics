# Code guide

Start with `run_analysis.py`. It coordinates acquisition, audit, estimation and figure generation; the numerical work is implemented in `src/`. The two sources have separate analytical paths and are never joined to each other.

## Pipeline and responsibilities

| Stage | Implementation | Main output |
|---|---|---|
| Download and verify inputs | `data_acquisition.acquire` | Checksum-verified files in `data/raw/`; Parquet conversions in `data/processed/` |
| Audit the household source | `data_validation.audit`; `preprocessing.price_fields` and `safe_product_join` | Source-quality and price-coverage tables; joins validated within completejourney |
| Assess household-only event feasibility | `promotion_detection.audit_events`; `visualization.figures` | Event-selection counts, feasibility decision and audit figures |
| Build store price histories | `store_panel.build_store_panel` | Valid prices, prior-calendar reference prices, discount rates and quantity/revenue outcomes |
| Estimate store dynamics | `event_study.run_store_effects` | Matched events locally; aggregate S, P, C, dynamic contrasts and covariance matrices for publication |
| Analyze household purchases | `household_analysis.household_analysis` | Within-household quantity, restricted waiting-time and 56-day purchase associations |
| Examine category totals | `category_check.category_check` | Secondary category-level diagnostic, with assortment limitations |
| Check sensitivity | `robustness.robustness` | Alternative definitions, placebo results, discount groups and influence checks |
| Generate research figures | `report_figures.report_figures` | Figures built from aggregate tables, without hand-entered estimates |

The household-only event screen fails with these data. That result is an output of the audit, not a software failure. The pipeline continues with the separately specified Dominick's store analysis and uses completejourney for household associations. An insufficient store sample, missing input or checksum mismatch stops execution.

## Follow the main estimate through the code

`build_store_panel` converts the source's multipurchase price into a per-package price (`PRICE / QTY`). Its SQL window excludes the current week and uses calendar-week distances, so neither future prices nor future outcomes enter the reference price. A recorded quantity of zero can coexist with an unknown price; these concepts are kept distinct.

`match_events` processes one product at a time. `_events_for_product` identifies sale runs, checks the full observation window, and chooses comparison stores using earlier sales. It stores both the observed series and baseline-adjusted differences in a local event table. The sale term totals all weeks of a sale; post-sale terms are individual weeks measured from its end.

`summarize` averages events equally within each category. `cluster_mean` computes the covariance of that mean with product clusters; `linear_summary` applies weights to obtain S, P(H) and C(H), including the covariance between their components. The offset ratio is reported only when the interval for S is entirely positive. It is an observed offset measure, not a structural estimate of household inventory.

In the household path, `fit_within` estimates fixed-effect associations and clusters uncertainty by household. `restricted_wait` retains purchases with no recorded next purchase by assigning the 56-day restriction. Index purchases must occur at least 56 days before the data endpoint. This addresses administrative follow-up, but cannot establish that a household continued shopping at the observed retailer.

## Running and changing the analysis

Use `python run_analysis.py --download --robustness` to reproduce all published analyses. Once inputs exist, `python run_analysis.py` recomputes the main analyses and figures. The `--robustness` flag recomputes sensitivity outputs; without it, any existing sensitivity tables remain on disk. For comparisons after changing specifications, rerun with `--robustness` and keep a separate results directory or checkout for the original outputs.

`configs/analysis.yaml` configures only the original household-source feasibility screen. Store reference-price defaults are in `build_store_panel`; event thresholds, follow-up length and isolation rules are arguments to `run_store_effects`. The published alternatives are explicitly listed in `robustness.py`. An exploratory change to these settings produces a new specification and should be identified as such, with its sample counts and limitations reported.

`lnd` means laundry detergent and `tti` means bathroom tissue. `units` means packages, not liters or rolls; `revenue` is implied historical sales dollars. Interpret coefficients using the units in the [results guide](../results/README.md), and consult [methodology](methodology.md) for assumptions and equations.

## Testing and data boundaries

Run `python -m pytest` without downloading research data. Test fixtures are deliberately small and artificial; they verify pricing, event boundaries, matching, covariance and censoring rules. They never generate empirical findings. Executed checks and reproduction limits are recorded in [validation](validation.md).

Raw files and household/store-product records are ignored by Git. Public outputs are aggregate tables and figures. A new output should meet the same boundary before being committed. Source-specific use conditions are in [data/README.md](../data/README.md); the project's code license does not grant rights to the source data.
