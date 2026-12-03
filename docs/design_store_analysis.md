> Historical initial two-type design. Current expanded definitions and multiplicity rules are documented in [methodology.md](methodology.md) and `extensions/v2/specification.json`.

# Store analysis design — fixed before demand effects are inspected

2026-12-04. The household-only RQ1 feasibility gate failed. The user approved two separate datasets. Dominick's store data are the primary source for RQ1; completejourney is a separate, processed household sample for RQ2. No rows or identifiers are linked across sources.

Primary category: laundry detergent; secondary category: bathroom tissue. These are the original storable-goods candidates with explicitly available official store-level files. We do not select categories using post-sale outcomes. A perishable-goods comparison is optional and will not be claimed from these two categories.

- Retain source records with OK=1, nonnegative MOVE, positive PRICE and QTY for price measurement. Unit price = PRICE/QTY; implied revenue = MOVE*PRICE/QTY. A zero PRICE is unknown, not free. No forward-filling prices.
- Reference: trailing 13 calendar weeks, excluding the current week, 90th percentile of valid prices; require at least 10 observations. This is a backward-looking comparison price, not a verified regular shelf price. Main reduction threshold: 10%.
- Event: an observed sale run of 1–4 weeks, with observed nonsale boundaries, four nonsale pre-weeks and eight nonsale post-weeks. Missing price status disqualifies the window. Report selection attrition; this conditions on observable, isolated promotions.
- Controls: the same UPC in other stores in the same calendar weeks, observed without a sale throughout the event window. Match on mean units in weeks -12 through -5, requiring six valid unit observations and at least one unit/week. Take up to five closest controls within a factor of two of treated pre-matching demand; require at least three controls. Neither post-sale quantities nor estimated effects determine matching.
- Outcome: treated units minus the unweighted mean of matched control units, centered by its mean in the four pre-event weeks. Weekly pre/post differences, the sum during the sale S, and cumulative S+P(H) are averaged equally across events. Pooled package units are not physical volume; primary interpretation remains within category and same UPC. Report scale relative to treated mean pre-event demand, not a percentage increase in total category demand.
- Uncertainty: account for repeated product promotions and common calendar shocks. Report cluster-based uncertainty and sensitivity to alternative grouping; event counts are not independent assignments. Avoid a causal label: endogenous promotion timing, unknown co-promotions, missing prices, and the lack of direct inventory/consumption measurements remain.
- Validate pre-trends, alternative 5%/20% thresholds, four-week horizon, reference-price variants, exclusion of coupon-tagged events, demand outliers, repeated-promotion windows, and pseudo-events in observed nonsale windows as feasible. Record all failures and restrictions.

The source SALE flag is incomplete; a blank is not evidence of no promotion. Display and feature exposure are not separately observed in the selected movement files. The resource contains historical experiments, but this project does not know random assignment and does not treat these events as randomized.
