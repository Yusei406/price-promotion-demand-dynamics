# Archived initial two-type analysis

This is the initial analysis, not the current seven-type summary. See [the current report](../research_report.md).

# Research report

## Question and evidence standard

Do observed promotion sales persist after the price reduction ends? The primary outcomes are store-product package sales and implied sales dollars. Household purchase timing is a separate, supplemental association. Neither source observes consumption or home inventory. Hypotheses were treated as propositions to test, not required conclusions.

The initial household-only design failed a price-observation audit. The source change and the store design were recorded before estimating store demand differences. The completejourney data were retained for within-household quantity and timing comparisons; no record-level linkage to Dominick’s is attempted.

## Main dynamic results

Numbers are equal-event mean adjusted package differences, with 95% UPC-cluster intervals. Each bounded sale lasts 1–4 weeks. Main detergent events cover 141 products and 86 stores; tissue events cover 47 products and 88 stores. These are 2,969 and 3,200 recurring observed events, **not that many independent randomized experiments**. They represent 3.75% and 5.93% of their respective bounded price-sale runs (79,234 and 53,968).

| Quantity outcome | Detergent | Tissue |
|---|---:|---:|
| During sale, S | +5.07 [+3.40, +6.74] | +67.87 [+26.62, +109.12] |
| Post-sale weeks 1–2 | -0.61 [-1.19, -0.03] | -1.01 [-4.56, +2.54] |
| Cumulative through +2 | +4.46 [+2.69, +6.22] | +66.86 [+26.36, +107.36] |
| Post-sale weeks 1–4 | -1.22 [-2.28, -0.17] | +5.02 [-0.31, +10.36] |
| Cumulative through +4 | +3.84 [+1.87, +5.82] | +72.89 [+31.33, +114.45] |
| Post-sale weeks 1–8 | -1.91 [-4.09, +0.27] | +7.72 [-2.26, +17.71] |
| Cumulative through +8 | +3.16 [+0.39, +5.93] | +75.59 [+32.08, +119.11] |

![Dynamic differences](../../results/figures/dynamic_effects.png)

For detergent, the 4-week offset is 24.1% [1.8%, 46.4%]; the 8-week offset is 37.7% [−7.3%, 82.7%]. The eight-week post-sale change includes zero. For tissue the 8-week offset is −11.4% [−26.9%, 4.2%]: the point estimate implies additional post-sale sales rather than a dip. Negative ratios are retained. These are not percentages of sales caused by stockpiling.

Detergent implied sales dollars rise by $19.77 [$10.02, $29.52] during the sale, but only $3.40 [−$11.78, $18.57] cumulatively through week +8. Tissue has corresponding estimates of $41.52 [$23.40, $59.64] and $48.69 [$27.94, $69.43]. These are historical nominal receipt proxies, not profit, inflation-adjusted welfare, or ROI.

Main pretrend diagnostic p-values are 0.197 (detergent) and 0.092 (tissue). Failing to reject a pretrend test does not establish a valid counterfactual. Main average pre-sale volume is 8.51 detergent packages/week and 59.99 tissue packages/week; package sizes and event durations differ, so absolute levels should not be compared as physical demand.

## What changes under alternative definitions?

| Detergent specification | Events | P(8), packages | C(8), packages |
|---|---:|---:|---:|
| main | 2,969 | -1.91 [-4.09, +0.27] | +3.16 [+0.39, +5.93] |
| threshold_05 | 2,416 | -2.10 [-4.10, -0.11] | +3.54 [+1.01, +6.06] |
| threshold_20 | 3,107 | +0.51 [-2.62, +3.64] | +7.14 [+3.34, +10.94] |
| reference_max | 2,769 | -1.58 [-3.69, +0.53] | +3.77 [+1.35, +6.20] |
| reference26 | 2,260 | +0.15 [-2.02, +2.32] | +5.54 [+2.69, +8.39] |
| repeated_sales | 4,521 | -0.56 [-2.40, +1.28] | +4.72 [+2.18, +7.27] |
| prevolume5 | 2,210 | -2.17 [-5.00, +0.65] | +4.40 [+0.87, +7.93] |
| prevolume99 | 2,939 | -1.63 [-3.54, +0.29] | +3.30 [+0.82, +5.78] |
| no_coupon_tag | 2,969 | -1.91 [-4.09, +0.27] | +3.16 [+0.39, +5.93] |
| placebo | 51,626 | -0.07 [-0.15, +0.01] | -0.06 [-0.15, +0.02] |

![Definition sensitivity](../../results/figures/robustness.png)

The main post-sale dip is not stable: it reverses sign at a 20% sale threshold and with a 26-week price reference. These alternatives also show pretrend concerns (p≈0.047 and p≈0.005). Tissue’s 5% and 20% threshold variants likewise reject flat pretrends. Changing definitions changes samples and the meaning of “normal,” so these are not estimates of the causal effect of increasing discounts.

Detergent pseudo-event differences are close to zero; tissue pseudo-event intervals also include zero. These placebo results do not validate price exogeneity. Excluding explicit coupon-tagged paths leaves the detergent sample unchanged, so it provides little additional evidence. Missing display/feature data remain an unresolved confounder.

Across leave-one-product-out checks, detergent C(8) ranges from 2.73 to 3.93 packages and tissue C(8) from 56.12 to 81.02. Thus a single product is not solely responsible for the cumulative sign, although tissue magnitudes vary substantially. Alternative store and calendar-block intervals are distributed in the tables. Four-week follow-up is also re-estimated on its own eligible sample.

## Household evidence

The separate household analysis conditions on an observed purchase. It compares the same household and, for purchase quantity, the same product, with calendar-week effects and coupon controls. Waiting time is restricted to 56 days, and index purchases in the final 56 days are excluded by date, rather than dropping purchasers without a subsequent purchase.

| Adjusted purchaser association | Detergent | Tissue |
|---|---:|---:|
| Packages per product purchase | +0.03 [-0.02, +0.08] | +0.08 [-0.05, +0.22] |
| Restricted days to next category purchase | +0.94 [-0.50, +2.38] | +3.27 [+2.08, +4.46] |
| Subsequent purchase days in 56 days | -0.08 [-0.17, +0.02] | -0.00 [-0.15, +0.14] |
| Index + subsequent category packages | -0.04 [-0.17, +0.08] | -0.00 [-0.21, +0.20] |

![Household associations](../../results/figures/household_evidence.png)

Tissue purchases on discount are followed by a longer recorded wait, including when conditioning on purchase quantity. The evidence on quantity, subsequent frequency and cumulative quantity is imprecise. Longer waits are consistent with purchase timing shifts but also with shopper selection and shopping elsewhere. The timing and aggregate results come from different retailers/periods and cannot be combined into a mechanistic decomposition. No household participation effect for a pre-defined population is estimated.

## Secondary questions and unresolved mechanisms

The detergent 10–20% depth group has 2,816 events (130 products): S=4.04 [2.53, 5.56] and C(8)=2.17 [−0.59, 4.93]. The 20–30% group has 129 events (40 products): S=16.38 [6.19, 26.57] and C(8)=13.11 [−2.66, 28.88]. The detergent 30%+ group has only 24 events. Tissue has 3,135 events in 10–20% and only 65 in deeper groups combined. Groups below 100 events or 10 products are not given inferential summaries. There is no reliable optimal-discount conclusion.

Both primary categories are storable. A comparison against fresh goods is not estimated; no causal perishability claim follows. A secondary observed-category check retains recorded zero sales, but is not balanced for category demand or assortment. Its C(8) is −15.40 [−81.07, 50.26] for detergent and +154.91 [−549.84, 859.65] for tissue. These broad intervals leave category expansion and brand substitution unresolved.

## Answers to the hypotheses and business implications

- H1: positive adjusted during-sale sales differences in both selected primary samples; not proof of causality.
- H2/H3: a detergent post-sale dip and attenuation in the main definition, but not stable across definitions; not supported as a universal pattern. Tissue has no clear post-sale dip.
- H4: deeper discounts have larger descriptive detergent lifts, with limited support and endogenous discount choice; no causal dose response established.
- H5: not tested, because no adequate perishable comparator was developed.

A practical promotion scorecard should keep during-sale units, subsequent units, cumulative units and cumulative sales dollars separate, with an explicit horizon and uncertainty. In the selected detergent sample, the attractive short-period dollar lift is not accompanied by a precise eight-week dollar lift. This supports measuring the longer horizon, not assuming a universal correction factor. Do not use 37.7% as a budget multiplier. Before a pricing recommendation, obtain complete shelf prices including zero-sales weeks, display/feature exposure, costs, assortment/stockouts, and ideally randomized or plausibly exogenous promotion variation.

## Reliability and scope

The strongest evidence is a reproducible description of selected promotion episodes and an honest feasibility gate. The weakest step is causal attribution: promotion scheduling, missing prices at zero sales, retailer participation, unobserved marketing and dependence across products can all matter. Confidence intervals measure sampling variation under the stated clustering assumptions; they do not remove these biases. The project cannot estimate how much of a sale spike is caused by household inventories, total-market consumption, profit, or an optimal discount. This limitation is a substantive finding, not a reason to manufacture a cleaner result.
