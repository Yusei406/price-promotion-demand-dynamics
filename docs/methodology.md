# Methods and estimands

## 1. Design and selection

The pre-estimation store design is preserved in [design_store_analysis.md](design_store_analysis.md). The original household-only feasibility screen is in `configs/analysis.yaml`; those settings apply to that screen, not to the store estimator. Main store parameters are explicit defaults in `store_panel.py` and `event_study.py`; alternatives are enumerated in `robustness.py`.

For store s, UPC j, source week t, the valid unit price is PRICE/QTY. MOVE is the number of packages, including individual units within temporary multipurchase offers. Revenue is MOVE×PRICE/QTY. We exclude OK=0 records from both price and outcome measurement. Zero prices are unobserved prices, not free goods. The selected files never have a positive price when MOVE=0: requiring complete prices consequently selects positive-sales windows. We do not impute those prices or claim a full-population sales effect.

The reference price is the 90th percentile of valid unit prices during the preceding 13 **calendar** weeks, excluding the current week, with at least 10 observations. No future outcomes enter it. This reference can differ from a true regular price and can respond to persistent promotions. Sales are reductions of at least 10%. A blank source SALE flag is not a reliable nonpromotion label; source tags are used only in diagnostics. A threshold change changes both treatment definition and the event sample.

A main event is a bounded 1–4-week sale run, surrounded by four observed nonsale pre-weeks and eight observed nonsale post-weeks. Missing status disqualifies a window. A candidate control must have the same UPC and observed nonsale status for the entire treated window. Matching uses average valid units in weeks −12 to −5, requires six observations and at least one unit/week, and selects up to five stores within a factor of two of the treated mean. At least three controls are required. Sorting ties by store ID makes selection deterministic. No post-sale quantity or fitted effect is used to choose events or controls; however, observing prices itself depends on sales.

## 2. Matched dynamic contrast

Let D(e,t) be treated units minus the unweighted mean of matched control units in the same week. Let B(e) be its average over the four pre-sale weeks. For an event of duration L:

- S(e) = sum of D(e,t) during the sale − L×B(e).
- P(e,H) = sum of D(e,t) for H weeks after the sale − H×B(e).
- C(e,H) = S(e) + P(e,H).

We average each event equally within category. This is a matched, baseline-adjusted event contrast, not a standard absorbing-treatment two-way fixed-effect DiD. Pre-week contrasts are relative to the mean of all four pre-weeks, so they sum to zero. The pretrend Wald test uses three independent contrasts and an asymptotic chi-square reference; it is a diagnostic, not proof of parallel counterfactual trends.

A causal interpretation would require matched stores to have parallel untreated trajectories, no anticipation or spillovers, correctly observed treatment, and no unmeasured changing differences in displays, advertising, assortment or local demand. These conditions are not established. The reported quantities are adjusted associations for selected observed events. Store changes common to treated and controls cancel only to the extent that they affect both similarly.

## 3. Uncertainty and ratios

For the event-outcome vector y(e), the cluster sandwich covariance of its mean is G/(G−1) times the sum of outer products of within-product residual sums, divided by N². Entire event vectors are clustered by UPC. This permits repeated sales, overlapping windows, and reused controls for the same product. Confidence intervals use a t critical value with G−1 degrees of freedom. Linear combinations use the full covariance, not the sum of marginal variances.

The offset ratio is −100×P(H)/S. It is computed only when S's 95% lower confidence bound exceeds zero. Its interval uses the delta method, including the S–P covariance. Values are not constrained to [0,100]. It is a descriptive offset, not the share caused by stockpiling. Ratio intervals are approximate; the wide detergent interval should not be promoted as a precise managerial estimate.

Alternative intervals cluster event starts in 13-week calendar blocks or by focal store. These are sensitivity analyses, not a claim to solve every cross-product/store dependence. Main UPC clustering may miss shared local shocks across different products. The category diagnostic uses calendar-block clustering plus a store-cluster alternative because category outcomes are reused across product events.

## 4. Household associations

Household data are never merged with Dominick's. Lines with nonpositive quantity/retailer receipts or negative reconstructed customer payment are excluded (the last rule removes two tissue lines, no detergent lines). Within each selected completejourney category, the purchased-product quantity model uses household×product effects, calendar-week effects, a receipt discount indicator (at least 10%), and any manufacturer/matching coupon indicator. Singleton entities are excluded because they provide no within-entity information. Models condition on a purchase; they do not estimate participation effects for all eligible households.

For timing, aggregate purchase lines into household×category×local-calendar-day occasions. Multiple baskets on the same day do not create zero-day gaps. A category-day discount uses total retail discount divided by total reconstructed reference spend. Waiting time is min(days to next recorded category purchase,56). All index purchases must occur at least 56 days before the dataset endpoint. No next purchase becomes 56 days rather than exclusion. This is a restricted waiting-time estimand, not an uncensored lifetime mean. Models include household effects, week effects and coupons; a secondary model conditions on log quantity, a possible mediator. Standard errors cluster by household.

Additional conditional outcomes are subsequent purchase days, subsequent packages and index-plus-subsequent packages within 56 days. These are quantities bought at the observed retailer, not consumption; different package sizes can enter category totals. A day-based curve is an unadjusted descriptive survival share over 0–55 days. Households can leave the observed retailer before the administrative endpoint, so administrative follow-up does not guarantee actual participation; this remains a limitation. We do not select on future household activity or impose an invented inventory model.

## 5. Category and other-promotion checks

The category diagnostic sums observed valid MOVE over recorded UPCs in each store/week. True recorded zeros are retained here even when price is unknown. It reuses main matched stores, removes duplicate identical store/window/control sets, and requires at least 95% OK records in every store-week. It does not fix assortment or match on category demand. Its wide intervals cannot separate substitution, measurement changes and new category demand. Product-level cumulative lift must not be relabelled category expansion.

The movement files do not separately identify display and feature exposure. We do not pretend to control for them. Excluding explicitly coupon-tagged paths is a limited check; a blank tag is not a guarantee. Repeated-sale windows answer a different descriptive question because later promotions can contribute to their cumulative outcome.
